"""Package the real-time campus, research tools and local reference material."""

from __future__ import annotations

import argparse
import base64
import gzip
import hashlib
from html import escape
import json
from pathlib import Path
from shutil import copyfile
from zipfile import ZIP_DEFLATED, ZipFile

INTERFACE = Path(__file__).resolve().parent
ATLAS = INTERFACE / "atlas"
CAMPUS = INTERFACE.parent
ROOT = CAMPUS.parent
GENERATED = CAMPUS / "generated"
DIST = ROOT / "dist"
PACKAGE = DIST / "BNBU"
LEGACY = DIST / "BNBU_Campus_Full_v89" / "双击查看_校园3D.html"


def b64(data):
    return base64.b64encode(data).decode("ascii")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def embedded(key, data):
    return f'<script id="asset-{key}" type="application/octet-stream">{data}</script>'


def render_page(full_release=False):
    """Keep startup independent of HTTP, including textures and saved-view previews."""
    meta = GENERATED / "campus.json"
    scene = json.loads(meta.read_text(encoding="utf8"))
    model = GENERATED / scene["model"]["file"]
    if sha256(model) != scene["model"]["sha256"]:
        raise ValueError("Rebuild the exterior. Model and catalogue disagree.")
    assets = [embedded(key, b64(gzip.compress(path.read_bytes(), compresslevel=5, mtime=0)))
              for key, path in (("exterior", model), ("campus", meta))]
    materials = ATLAS / "materials"
    manifest = json.loads((materials / "sources.json").read_text(encoding="utf8"))
    for name, entry in manifest["files"].items():
        asset = materials / name
        if sha256(asset) != entry["sha256"]:
            raise ValueError("Material checksum mismatch for " + name)
        assets.append(embedded(name, b64(asset.read_bytes())))
    # The Commons images are unmodified Wikimedia thumbnail files.
    # Keep the reference metadata and their individual licenses with them.
    photo_dir = CAMPUS / "evidence/comparisons"
    photos = json.loads((photo_dir / "views.json").read_text(encoding="utf8"))
    public = {}
    for name, photo in photos.items():
        asset = photo_dir / photo["file"]
        if photo["source"] not in scene["sources"] or sha256(asset) != photo["sha256"]:
            raise ValueError("Invalid reference photo " + name)
        assets.append(embedded("photo-" + name, b64(asset.read_bytes())))
        public[name] = {key: value for key, value in photo.items() if key not in ("start", "prior", "anchors")}
    assets.append(embedded("photographs", json.dumps(public, ensure_ascii=False)))
    views = {}
    for name in scene["cameras"]:
        path = ATLAS / "views" / (name + ".jpg")
        if path.exists():
            views[name] = b64(path.read_bytes())
    gallery={k:{"en":scene["cameras"][k]["en"],"zh":scene["cameras"][k]["cn"]} for k in views}
    assets.append(embedded("views", json.dumps(views)))
    # Keep a text directory and JPEG views readable even without WebGL or gzip.
    assets.append(embedded("directory", json.dumps(gallery, ensure_ascii=False)))
    bundle = (INTERFACE / "dist" / "atlas.js").read_text(encoding="utf8")
    css = (ATLAS / "style.css").read_text(encoding="utf8")
    template = (ATLAS / "index.html").read_text(encoding="utf8")
    html = template.replace("/*__STYLE__*/", css).replace("/*__BUNDLE__*/", bundle)
    if full_release:
        html=html.replace('<html lang="en">','<html lang="en" data-credits'+(' data-research' if LEGACY.is_file() else '')+'>',1)
    html = html.replace("<!--__ASSETS__-->", "\n".join(assets))
    PACKAGE.mkdir(exist_ok=True, parents=True)
    index = PACKAGE / "index.html"
    index.write_bytes(html.encode("utf8"))
    print("Standalone viewer", index.stat().st_size, "bytes,", len(views), "thumbnails")
    return scene


def credits(scene):
    photos = json.loads((CAMPUS / "evidence/comparisons/views.json").read_text(encoding="utf8"))
    credit_items = []
    for photo in photos.values():
        source = scene["sources"][photo["source"]][1]
        credit_items.append(f'<li><a href="{escape(source)}">{escape(photo["title"])}</a> '
                            f'by {escape(photo["author"])} · {escape(photo["date"])} · '
                            f'<a href="{escape(photo["terms"])}">{escape(photo["license"])}</a></li>')
    items = []
    for title, url, date, note in scene["sources"].values():
        items.append(f'<li><a href="{escape(url)}">{escape(title)}</a> · {escape(date or "Undated")}<br>{escape(note)}</li>')
    three = (INTERFACE / "node_modules/three/LICENSE").read_text(encoding="utf8")
    html = f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>BNBU · Model sources</title>
<style>body{{font:16px/1.55 system-ui;color:#17364d;margin:40px auto;max-width:720px;padding:0 20px}}
a{{color:#155387}}li{{margin-bottom:17px}}pre{{white-space:pre-wrap}}</style>
<a href="index.html">← Open the 3D campus</a>
<h1>Model sources and licenses</h1>
<p>Independent visual reconstruction of BNBU, Zhuhai. No endorsement is implied.
The glazing, landscaping, connecting paths and entrances are estimates, unsuitable for surveying or wayfinding.</p>
<p>Geographic data © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>
under the <a href="https://opendatacommons.org/licenses/odbl/1-0/">Open Database License</a>.
<a href="outdoor_osm.json" download>Download the local extract</a> and
<a href="campus.json" download>reconstructed site database</a>. Please preserve attribution.</p>
<p>Terrain context from the <a href="https://terrain.ardupilot.org/SRTM1/N22E113.hgt.zip">N22E113 elevation tile</a>.
Surface textures and sky from <a href="https://polyhaven.com/license">Poly Haven</a>, CC0.
<a href="materials.json">Asset names and checksums</a>.</p>
<h2>Photo comparisons</h2>
<p>These Wikimedia Commons thumbnails are included unchanged. The comparison slider masks part of each image on screen.
The license beside each photo applies to that photo. The 3D geometry is a separate reconstruction.</p>
<ul>{''.join(credit_items)}</ul>
<h2>Architecture and landscape</h2>
<p>Links lead to the original photos, designs and maps. The viewer renders new geometry locally.</p>
<ol>{''.join(items)}</ol>
<h2>Rendering</h2><pre>{escape(three)}</pre></html>"""
    (PACKAGE / "credits.html").write_bytes(html.encode("utf8"))


def package(scene, archive=True):
    credits(scene)
    files = {
        "outdoor_osm.json": CAMPUS / "evidence/outdoor_osm.json",
        "materials.json": ATLAS / "materials/sources.json",
        "EXTERIOR_REFERENCES.md": CAMPUS / "EXTERIOR_REFERENCES.md",
        "campus.json": GENERATED / "campus.json",
        scene["model"]["file"]: GENERATED / scene["model"]["file"],
    }
    if LEGACY.is_file():files["research.html"]=LEGACY
    for target, source in files.items():
        copyfile(source, PACKAGE / target)
    names = sorted([*files, "credits.html", "index.html"])
    manifest = dict(version=scene["version"], coverage=scene["coverage"], model=scene["model"],
                    files={name: sha256(PACKAGE / name) for name in names})
    (PACKAGE / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    if archive:
        path = DIST / "BNBU.zip"
        with ZipFile(path, "w", ZIP_DEFLATED, compresslevel=4) as z:
            for name in [*names, "manifest.json"]:
                z.write(PACKAGE / name, "BNBU/" + name)
        print("Portable archive", path.stat().st_size, "bytes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--page-only", action="store_true", help="Rebuild the standalone view only.")
    parser.add_argument("--no-zip", action="store_true")
    args = parser.parse_args()
    scene = render_page(not args.page_only)
    if not args.page_only:
        package(scene, not args.no_zip)
