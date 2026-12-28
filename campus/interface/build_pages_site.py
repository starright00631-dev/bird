"""Publish the VERIFIED self-contained offline campus viewer as a GitHub Pages site.

No CDN, no remote GLB fetch, no external build output dependencies.
The source of truth is the exact HTML that passed offline Chromium QA.
"""
from __future__ import annotations
from shutil import copyfile
from package_exterior import PACKAGE, LEGACY, DIST, sha256
import json
import os


OFFLINE = LEGACY
BUNDLE = OFFLINE.parent
PAGES = DIST / "pages-site"
PUBLIC = ("index.html", "research.html", "credits.html", "outdoor_osm.json", "materials.json", "campus.json")
PROJECT_URL="https://starright00631-dev.github.io/bird/"

def _redirect(target,source):
    # Relative targets work beneath a GitHub project base path (/bird/),
    # as well as for local preview and any future custom domain.
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="refresh" content="0; url={target}">
<title>BNBU Campus Viewer — moved to current version</title>
<link rel="canonical" href="{PROJECT_URL}">
<script>location.replace({json.dumps(target)});</script>
</head><body><main>
<h1>BNBU Campus 3D viewer has moved</h1>
<p>The {source} file is a legacy path. The new viewer is standalone and includes all model assets.</p>
<p><a href="{target}">Open current BNBU 3D viewer</a></p>
</main></body></html>
"""

def build():
    assert OFFLINE.is_file(),f"First run campus/interface/build_package.py: missing {OFFLINE}"
    source=OFFLINE.read_bytes()
    assert len(source)>1_000_000 and b'id="embedded-v89"' in source
    for key in ["v89-architecture","v89-edges","v75-glass","v74-hotspots","gis","dsm"]:
        assert ('id="embedded-'+key+'"').encode() in source,key
    assert b'cdn.jsdelivr' not in source and b'unpkg.com' not in source
    assert b'window.__BNBU_VERSION__' in source
    PAGES.mkdir(parents=True,exist_ok=True)
    release=json.loads((PACKAGE / "manifest.json").read_bytes())
    assert release["files"]["research.html"] == sha256(OFFLINE)
    index=(PACKAGE/"index.html").read_bytes()
    for key in ("exterior","campus","views"):
        assert ('id="asset-'+key+'"').encode() in index, key
    for file in PUBLIC:
        assert sha256(PACKAGE / file) == release["files"][file], f"Rebuild the release before staging {file}"
        copyfile(PACKAGE / file, PAGES / file)
    (PAGES/"campus").mkdir(parents=True,exist_ok=True)
    for path,target in [
        ("campus/viewer.html","../index.html"),
        ("campus/index.html","../index.html"),
        ("viewer.html","./index.html")]:
        (PAGES/path).write_text(_redirect(target,path),encoding="utf-8")
    (PAGES/"404.html").write_text(
        f'<!doctype html><html><head><meta charset="utf-8"><title>BNBU Viewer</title>'
        f'</head><body><h1>Page not found</h1>'
        f'<p>The campus viewer is at <a href="{PROJECT_URL}">{PROJECT_URL}</a>.</p></body></html>',
        encoding="utf-8")
    (PAGES/".nojekyll").write_text("",encoding="utf-8")
    manifest=json.loads((BUNDLE/"manifest.json").read_text(encoding="utf-8"))
    info={
        "project":"BNBU campus model","version":release["version"],
        "viewer":"Offline 3D exterior and patrol records",
        "model":release["model"], "coverage":release["coverage"],
        "research":{"path":"research.html","version":"v89","model_mesh_count":manifest["mesh_count"],
            "gis_features":manifest["GIS_feature_count"],"sha256":sha256(PAGES/"research.html")},
        "source_offline_html_sha256":release["files"]["index.html"],
        "site_index_html_sha256":sha256(PAGES/"index.html"),
        "source_commit":os.environ.get("GITHUB_SHA","local"),
        "legacy_routes":["campus/viewer.html","campus/index.html","viewer.html"],
        "url":PROJECT_URL
    }
    assert info["source_offline_html_sha256"]==info["site_index_html_sha256"]
    (PAGES/"site-status.json").write_text(json.dumps(info,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    allowed={*PUBLIC,*info["legacy_routes"],".nojekyll","404.html","site-status.json"}
    for p in PAGES.rglob("*"):
        if p.is_symlink() or (p.is_file() and p.relative_to(PAGES).as_posix() not in allowed):
            raise ValueError(f"Unexpected file in the publish directory: {p}")
    return info

if __name__=="__main__":
    print(json.dumps(build(),ensure_ascii=False,indent=2))
