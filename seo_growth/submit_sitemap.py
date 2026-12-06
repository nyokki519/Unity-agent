"""Submit the Unity sitemap once on demand, using existing Search Console credentials."""
import json
import os
from urllib.parse import quote
from xml.etree import ElementTree
from .audit import fetch

SITE = "https://nyokki519.github.io/unityHP/"
SITEMAP = SITE + "sitemap.xml"
PUBLIC_PAGES = (SITE, SITE + "cafe-community/", SITE + "events/")
GOOGLE_URL = (
    "https://www.googleapis.com/webmasters/v3/sites/"
    + quote(SITE, safe="") + "/sitemaps/" + quote(SITEMAP, safe="")
)


def submit(put, read=fetch):
    status, _, body = read(SITEMAP, max_bytes=20_000)
    if status != 200:
        return "published_sitemap_unavailable"
    root = ElementTree.fromstring(body)
    locs = {node.text for node in root.findall("./{*}url/{*}loc")}
    if not set(PUBLIC_PAGES).issubset(locs):
        return "published_sitemap_incomplete"
    for url in PUBLIC_PAGES:
        status, _, body = read(url)
        if status != 200 or f'href="{url}"' not in body:
            return "published_page_not_verified"
    status = put(GOOGLE_URL)
    if status in (200, 204):
        return "submitted"
    if status in (401, 403):
        return "google_permission_required"
    return "google_http_" + str(status)


def main():
    raw = os.environ.get("GSC_CREDENTIALS_JSON")
    if not raw:
        print("missing_gsc_credentials")
        return 1

    try:
        import google.auth
        from google.auth.transport.requests import AuthorizedSession

        credentials, _ = google.auth.load_credentials_from_dict(
            json.loads(raw), scopes=["https://www.googleapis.com/auth/webmasters"]
        )
        with AuthorizedSession(credentials) as session:
            status = submit(lambda url: session.put(url, timeout=30, allow_redirects=False).status_code)
    except (ElementTree.ParseError, OSError):
        status = "public_site_unavailable"
    except Exception:
        status = "connection_or_credentials_unavailable"

    print(status)
    return 0 if status == "submitted" else 1


if __name__ == "__main__":
    raise SystemExit(main())
