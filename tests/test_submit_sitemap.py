import unittest
from unittest.mock import Mock

from seo_growth.submit_sitemap import GOOGLE_URL, PUBLIC_PAGES, SITEMAP, submit


class SitemapSubmissionTest(unittest.TestCase):
    def test_submit_only_published_unity_sitemap(self):
        put = Mock(return_value=204)
        self.assertEqual(submit(put, self.fetch), "submitted")
        put.assert_called_once_with(GOOGLE_URL)

    def test_missing_new_page_never_submits(self):
        put = Mock()

        def stale(url, **kwargs):
            if url == PUBLIC_PAGES[-1]:
                return 404, {}, ""
            return self.fetch(url, **kwargs)

        self.assertEqual(submit(put, stale), "published_page_not_verified")
        put.assert_not_called()

    def test_denied_write_is_reported(self):
        self.assertEqual(submit(lambda _: 403, self.fetch), "google_permission_required")

    @staticmethod
    def fetch(url, **kwargs):
        if url == SITEMAP:
            pages = "".join(f"<url><loc>{page}</loc></url>" for page in PUBLIC_PAGES)
            return 200, {}, f"<urlset>{pages}</urlset>"
        return 200, {}, f'<link rel="canonical" href="{url}">'
