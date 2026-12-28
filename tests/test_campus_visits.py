"""These fixtures exercise the field contract. They are not observations of BNBU."""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

import pytest

from birdglass.bnbu_monitoring import run_monitoring
from birdglass.campus_visits import VISIT_FORMAT, monitoring_input, template


@pytest.fixture
def inputs():
    sites = {
        "LRC": {"status": "mapped", "alias": "", "bounds": [90, -110, 207, -22]},
        "N-LRC": {"status": "design", "bounds": [-320, 1412, -200, 1520]},
    }
    campus = {"version": "bnbu-exterior-1", "model": {"sha256": "c" * 64}, "sites": sites}
    pane = {"pane_id": "EXAMPLE-14", "building_id": "LRC", "facade_id": "front", "model_version": "survey-1"}
    registry = {"dataset_kind": "field", "panes": [{
        "identity": pane, "floor": "2", "bay": "14", "coordinate_system": "example-ENU",
        "geometry_source_id": "example-survey", "outward_azimuth_deg": 180, "registration_error_m": .1,
        "corners_m": [[0, 0, 0], [2, 0, 0], [2, 0, 3], [0, 0, 3]],
        "photos": [{"photo_id": "annotation", "source_id": "source", "captured_at": "2026-04-01T10:00:00+08:00"}],
        "field_verified_at": "2026-04-01T10:31:00+08:00",
    }]}
    visits = []
    for i, state in enumerate(["completed", "interrupted", "not_surveyed", "completed"]):
        visits.append({
            "id": "visit-" + str(i) * 32, "model": campus["version"], "asset": campus["model"]["sha256"],
            "site": "LRC", "point": [171, -82, 6.75], "normal": [0, -1, 0], "finish": "glass",
            "view": [226, -134.9, 2.97, 204, -49, 4.38, 59], "walk": False, "mood": 0,
            "start": f"2026-04-03T1{i}:00:00+08:00", "end": f"2026-04-03T1{i}:14:00+08:00",
            "state": state, "effortMinutes": 12 if state == "completed" else None,
            "count": i if state == "completed" else None, "notes": "练习", "observer": "Team 7",
        })
    payload = {"format": VISIT_FORMAT, "visits": visits}
    review = template(payload, campus)
    review["evidence_snapshot_id"] = "example-observer-1"
    review["time_blocks"] = [{"time_block_id": "am", "start": "2026-04-03T06:00:00+08:00",
                              "end": "2026-04-03T14:00:00+08:00"}]
    for i, row in enumerate(review["reviews"]):
        row.update(decision="include", reviewer_id="example", reviewed_at="2026-04-04T13:21:00+08:00",
                   basis="Example comparison to the photo", pane=deepcopy(pane),
                   source_id=f"example-log-{i}", time_block_id="am")
    return payload, campus, review, registry


def test_complete_and_missing_visits(inputs):
    data = monitoring_input(*inputs)
    assert data["field_review"][1]["state"] == "interrupted"
    assert data["field_review"][0]["point"] == [171, -82, 6.75]
    assert [p["status"] for p in data["patrols"]] == ["surveyed", "unknown", "not_surveyed", "surveyed"]
    assert [p["effort_hours"] for p in data["patrols"]] == [.2, None, None, .2]
    result = run_monitoring(data)
    pane = result["panes"][0]
    assert [r["target"] for r in pane["patrols"]] == [0, None, None, 1]
    assert pane["effective_patrol_hours"] == pytest.approx(.4)
    assert all(score["value"] is None for score in pane["risk_predictions"].values())
    assert pane["pane"]["optical_mechanism"] == "unknown"
    inputs[2]["reviews"][-1]["decision"] = "exclude"
    data = monitoring_input(*inputs)
    assert len(data["patrols"]) == 3 and len(data["field_review"]) == 4


@pytest.mark.parametrize("change", [
    {"count": False}, {"count": None}, {"count": -1}, {"effortMinutes": 0},
    {"state": "interrupted"}, {"effortMinutes": 15}, {"site": "N-LRC"},
    {"model": "v89"}, {"asset": "other"}, {"site": "unknown"}, {"normal": [0, 0, 0]},
    {"point": [6000, 1, 2]}, {"end": "2026-04-04T19:00:00Z"},
    {"start": "2026-02-30T10:10:00+08:00"}, {"pane_id": "EXAMPLE-14"},
])
def test_invalid_export_is_not_reviewable(inputs, change):
    inputs[0]["visits"][0].update(change)
    with pytest.raises(ValueError):
        template(*inputs[:2])


@pytest.mark.parametrize("change", [
    {"decision": "pending"}, {"visit_id": "absent"}, {"site": "OTHER"}, {"basis": " "},
    {"reviewed_at": "2026-03-03T00:01:00+08:00"}, {"reviewed_at": "2026-04-04T17:20:00"},
    {"reviewer_id": ""}, {"source_id": ""}, {"visit_sha256": "different"},
])
def test_review_is_mandatory(inputs, change):
    inputs[2]["reviews"][1].update(change)
    with pytest.raises(ValueError):
        monitoring_input(*inputs)


def test_changed_record_cannot_reuse_review(inputs):
    inputs[0]["visits"][0]["notes"] += " revised"
    with pytest.raises(ValueError, match="changed"):
        monitoring_input(*inputs)


def test_mapping_requires_independent_geometry_and_matching_identity(inputs):
    for field in ("pane_id", "building_id", "facade_id", "model_version"):
        altered = deepcopy(inputs)
        altered[2]["reviews"][0]["pane"][field] = "other"
        with pytest.raises(ValueError):
            monitoring_input(*altered)
    inputs[3]["dataset_kind"] = "synthetic"
    with pytest.raises(ValueError, match="field"):
        monitoring_input(*inputs)
    inputs[3]["dataset_kind"] = "field"
    inputs[3]["panes"][0]["field_verified_at"] = None
    with pytest.raises(ValueError):
        monitoring_input(*inputs)


def test_no_missing_extra_or_overlapping_patrols(inputs):
    review = inputs[2]
    row = review["reviews"].pop()
    with pytest.raises(ValueError, match="Each visit"):
        monitoring_input(*inputs)
    review["reviews"].extend([row, row])
    with pytest.raises(ValueError, match="duplicate review"):
        monitoring_input(*inputs)
    review["reviews"].pop()
    inputs[0]["visits"][3].update(start="2026-04-03T10:13:00+08:00")
    row["visit_sha256"] = template(*inputs[:2])["reviews"][-1]["visit_sha256"]
    with pytest.raises(ValueError, match="overlap"):
        monitoring_input(*inputs)


def test_file_roundtrip(tmp_path, inputs):
    paths = []
    for i, item in enumerate(inputs):
        name = tmp_path / f"{i}.json"
        name.write_text(json.dumps(item), encoding="utf8")
        paths.append(str(name))
    cmd = [sys.executable, "-m", "birdglass.campus_visits", *paths[:2]]
    output = tmp_path / "template.json"
    subprocess.run([*cmd, str(output)], check=True)
    assert json.loads(output.read_bytes())["reviews"][0]["decision"] == "pending"
    reviewed = tmp_path / "monitoring.json"
    convert = [*cmd, str(reviewed), "--review", paths[2], "--registry", paths[3]]
    subprocess.run(convert, check=True)
    assert run_monitoring(json.loads(reviewed.read_bytes()))["site_validation"]["status"] == "awaiting_validation"
    assert subprocess.run(convert, capture_output=True).returncode != 0


@pytest.mark.parametrize("fov", [3, 7.2, 18.5, 90])
def test_inspection_view_round_trip(inputs, fov):
    payload, campus, _, _ = inputs
    payload["visits"][0]["view"][6] = fov
    assert len(template(payload, campus)["reviews"]) == 4
