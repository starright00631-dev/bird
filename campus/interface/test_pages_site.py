"""Check the local /bird/ deployment with a browser. Block third-party requests."""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import threading
from urllib.parse import urlsplit
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

from atlas_browser import launch, wait_ready
from build_pages_site import PAGES, PUBLIC, build


class ProjectHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if not self.path.startswith("/bird/"):
            self.send_error(404)
            return
        self.path = self.path[len("/bird"):]
        super().do_GET()

    def log_message(self, *args):
        pass


def check(channel=None):
    report = build()
    handler = functools.partial(ProjectHandler, directory=str(PAGES))
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}/bird/"
        try:
            with urlopen(base+"site-status.json") as response:
                data = json.load(response)
            assert data["source_offline_html_sha256"] == report["site_index_html_sha256"]
            with sync_playwright() as p:
                browser = launch(p, channel)
                page = browser.new_page(viewport={"width":1200,"height":820}, reduced_motion="reduce")
                errors = []
                def local(route):
                    url = route.request.url
                    if url.startswith(base) or urlsplit(url).scheme in ("blob", "data"):
                        route.continue_()
                    elif url.endswith("/favicon.ico"):
                        route.fulfill(status=204)
                    else:
                        errors.append(url[:100])
                        route.abort()

                page.route("**/*", local)
                page.on("pageerror", lambda err:errors.append(str(err)))
                page.set_default_timeout(120000)

                # Load on a project subpath. All three published bookmarks
                # must reach this exact entry and produce a rendered frame.
                for path in report["legacy_routes"]:
                    page.goto(base + path, wait_until="commit")
                    page.wait_for_url(base + "index.html", wait_until="domcontentloaded")
                    info = wait_ready(page)
                    assert info["model"] == report["version"]
                page.click("#help")
                assert page.locator('a[href="research.html"]').evaluate("a=>a.href") == base+"research.html"
                page.goto(base, wait_until="domcontentloaded")
                assert wait_ready(page)["station"] == "lake"
                for file in PUBLIC:
                    if not file.endswith(".html"):
                        assert page.request.get(base+file).ok, file
                page.goto(base+"credits.html")
                assert page.locator("a").first.evaluate("a=>a.href") == base+"index.html"
                response = page.goto(base+"research.html", wait_until="domcontentloaded")
                assert response.status == 200
                page.wait_for_function("window.__BNBU_READY__ === true",timeout=150000)
                page.wait_for_function("window.__BNBU_DEBUG__.v76BuildingCount()===30 && window.__BNBU_DEBUG__.v89MappedBuildingCount()===41")
                assert page.evaluate("window.__BNBU_VERSION__") == "v89"
                assert page.evaluate("window.__BNBU_DEBUG__.meshCount()") >= 450
                # A separate empty placeholder prompts for a building.
                assert page.locator("#architecture-v76-select option:not([value=''])").count() == 41
                assert not errors,errors
                browser.close()
            print("Project path, three redirects, embedded exterior, credits, source data and v89 passed.")
        finally:
            server.shutdown()
            thread.join()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel")
    check(parser.parse_args().channel)
