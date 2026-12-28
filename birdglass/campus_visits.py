"""Review local BNBU viewer notes before creating monitoring input.

A pin on a rendered surface is a candidate location. Only a documented,
reviewed match to a field-verified registration creates a monitoring row.
"""

from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import re

from .bnbu_monitoring import run_monitoring
from .pane_registry import PaneIdentity, PaneRegistry


VISIT_FORMAT = "bnbu-field-visits/1"
REVIEW_FORMAT = "bnbu-field-review/1"
FIELDS = set("id site model asset point normal finish view walk mood start end state "
             "effortMinutes count notes observer".split())
MATERIALS = set("surface glass balustrade stone brick frame roof solar metal screen meadow "
                "paving turf asphalt timber water bronze lamp bark leaves sprays foliage "
                "forest palm lattice mark fabric hvac sandstone slate".split())
STATUS = {"completed": "surveyed", "interrupted": "unknown", "not_surveyed": "not_surveyed"}


def digest(item):
    raw = json.dumps(item, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode("utf8")).hexdigest()


def identifier(value, name):
    if not isinstance(value, str) or not value or value.strip() != value:
        raise ValueError(f"Missing or invalid {name}")
    return value


def time(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:00\+08:00", value):
        raise ValueError("Expected minute precision and the Zhuhai offset +08:00")
    return datetime.fromisoformat(value)


def vector(values, length):
    return isinstance(values, list) and len(values) == length and all(
        type(n) in (int, float) and abs(n) <= 6500 and math.isfinite(n) for n in values)


def validate_visit(v, campus):
    if not isinstance(v, dict) or set(v) != FIELDS:
        raise ValueError("Unrecognized visit fields")
    if not re.fullmatch("visit-[0-9a-f]{32}", identifier(v["id"], "visit id")):
        raise ValueError("Invalid visit id")
    if v["model"] != campus["version"] or v["asset"] != campus["model"]["sha256"]:
        raise ValueError("Visit model mismatch. Use the matching campus.json from the original release.")
    site = campus["sites"].get(identifier(v["site"], "site"))
    if not site or site["status"] == "design":
        raise ValueError("Unknown site or proposed building")
    xmin, ymin, xmax, ymax = site["bounds"]
    point, normal, view = v["point"], v["normal"], v["view"]
    if (not vector(point, 3) or not xmin - 21 <= point[0] <= xmax + 21
            or not ymin - 21 <= point[1] <= ymax + 21 or not -5 <= point[2] <= 110
            or not vector(normal, 3) or abs(math.hypot(*normal) - 1) > 0.003
            or identifier(v["finish"], "finish") not in MATERIALS):
        raise ValueError("Invalid pin geometry")
    if (not vector(view, 7) or not .1 <= view[2] <= 4800 or not 3 <= view[6] <= 90
            or math.dist(view[:3], view[3:6]) < .01 or type(v["walk"]) != bool
            or type(v["mood"]) != int or v["mood"] not in (0, 1, 2)):
        raise ValueError("Invalid camera")
    for field, maximum in (("notes", 3000), ("observer", 100)):
        value = v[field]
        if not isinstance(value, str) or "\0" in value or len(value.encode("utf-16-le")) > 2 * maximum:
            raise ValueError(f"Invalid {field}")
    elapsed = (time(v["end"]) - time(v["start"])).total_seconds() / 60
    if elapsed <= 0:
        raise ValueError("Visit end must follow its start")
    count, effort = v["count"], v["effortMinutes"]
    if v["state"] == "completed":
        if type(count) != int or count < 0 or count > 2**53 - 1:
            raise ValueError("Completed search requires a nonnegative integer count")
        if type(effort) != int or not 0 < effort <= elapsed:
            raise ValueError("Invalid search effort")
    elif v["state"] not in ("not_surveyed", "interrupted") or count is not None or effort is not None:
        raise ValueError("Incomplete search must leave count and effort blank")


def visit_index(payload, campus):
    if (not isinstance(payload, dict) or set(payload) != {"format", "visits"}
            or payload["format"] != VISIT_FORMAT or not isinstance(payload["visits"], list)):
        raise ValueError("Expected a BNBU field notes backup")
    visits = {}
    for v in payload["visits"]:
        validate_visit(v, campus)
        if v["id"] in visits:
            raise ValueError(f"Duplicate visit {v['id']}")
        visits[v["id"]] = v
    if not visits:
        raise ValueError("No visits in file")
    return visits


def template(payload, campus):
    visits = visit_index(payload, campus)
    return {
        "format": REVIEW_FORMAT,
        "evidence_snapshot_id": "",
        "time_blocks": [],
        "reviews": [{
            "visit_id": key, "visit_sha256": digest(v),
            "site": v["site"], "decision": "pending",
            "reviewer_id": "", "reviewed_at": "", "basis": "",
            "pane": {"pane_id": "", "building_id": "", "facade_id": "", "model_version": ""},
            "source_id": "", "time_block_id": "",
        } for key, v in visits.items()]
    }


def monitoring_input(payload, campus, review, registry_data):
    """Return input accepted by the existing monitoring audit, or fail the entire batch."""
    visits = visit_index(payload, campus)
    if review["format"] != REVIEW_FORMAT or not isinstance(review["reviews"], list):
        raise ValueError("Unsupported review format")
    snapshot = identifier(review["evidence_snapshot_id"], "evidence snapshot")
    registry = PaneRegistry.from_dict(registry_data)
    if registry.dataset_kind != "field":
        raise ValueError("A field registry is required")
    seen, registered, panes, patrols, history = set(), {}, {}, [], []
    for record in review["reviews"]:
        key = identifier(record["visit_id"], "visit id")
        if key not in visits or key in seen:
            raise ValueError(f"Unknown or duplicate review {key}")
        seen.add(key)
        v = visits[key]
        if record["visit_sha256"] != digest(v) or record["site"] != v["site"]:
            raise ValueError(f"Visit changed after review was started: {key}")
        if record["decision"] not in ("include", "exclude"):
            raise ValueError(f"Review is pending: {key}")
        identifier(record["reviewer_id"], "reviewer")
        identifier(record["basis"], "review basis")
        reviewed = datetime.fromisoformat(record["reviewed_at"])
        if reviewed.utcoffset() is None or reviewed < time(v["end"]):
            raise ValueError("Review must be dated after the visit and include a UTC offset")
        history.append({**record, "state": v["state"], "model": v["model"], "asset": v["asset"],
                        "point": v["point"], "normal": v["normal"], "finish": v["finish"]})
        if record["decision"] == "exclude":
            continue
        identity = PaneIdentity(**record["pane"])
        site = campus["sites"][v["site"]]
        if identity.building_id != v["site"] and identity.building_id != site.get("alias"):
            raise ValueError("Pane is in a different building")
        pane = registry.require(identity, field_verified=True)
        if pane.field_verified_at > reviewed:
            raise ValueError("Review predates physical pane verification")
        registered[identity.pane_id] = pane
        panes[identity.pane_id] = {
            **identity.as_dict(), "registration_status": "field_verified",
            "registration_source_id": pane.geometry_source_id,
            "optical_mechanism": "unknown", "optical_source_id": None,
        }
        minutes = v["effortMinutes"]
        patrols.append({
            **identity.as_dict(), "patrol_id": key, "time_block_id": identifier(record["time_block_id"], "time block"),
            "start": v["start"], "end": v["end"], "source_id": identifier(record["source_id"], "source"),
            "status": STATUS[v["state"]], "detected_carcasses": v["count"],
            "effort_hours": None if minutes is None else minutes / 60,
        })
    if seen != visits.keys():
        raise ValueError("Each visit needs an explicit include or exclude review")
    if not patrols:
        raise ValueError("No visits were included")
    data = {
        "schema_version": 1, "evidence_kind": "bnbu_monitoring", "evidence_snapshot_id": snapshot,
        "pane_registry": PaneRegistry(registered.values()).as_dict(), "panes": list(panes.values()),
        "patrols": patrols, "time_blocks": review["time_blocks"], "field_review": history,
        "opaque_surfaces": [], "video_sessions": [], "approaches": [],
    }
    # In particular, this rejects duplicate or overlapping patrols, bad time
    # blocks, inconsistent identities and attempts to impute a missing count.
    run_monitoring(data)
    return data


def load(path):
    return json.loads(path.read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("visits", type=Path, help="JSON backup from Field notes")
    parser.add_argument("campus", type=Path, help="campus.json from the same release")
    parser.add_argument("output", type=Path, help="New review worksheet or monitoring input")
    parser.add_argument("--review", type=Path, help="Completed review worksheet")
    parser.add_argument("--registry", type=Path, help="Field-verified pane registry")
    args = parser.parse_args()
    if bool(args.review) != bool(args.registry):
        parser.error("Use --review and --registry together")
    try:
        payload, campus = load(args.visits), load(args.campus)
        if args.review:
            result = monitoring_input(payload, campus, load(args.review), load(args.registry))
        else:
            result = template(payload, campus)
        text = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        with args.output.open("x", encoding="utf8") as out:
            out.write(text)
    except (ValueError, TypeError, KeyError, OSError, OverflowError) as exc:
        parser.error(f"Cannot prepare field records: {exc}")
    print(f"Wrote {'monitoring input' if args.review else 'review worksheet'} to {args.output}")


if __name__ == "__main__":
    main()
