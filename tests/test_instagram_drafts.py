from datetime import datetime, timezone
import unittest

from seo_growth.instagram_drafts import draft_events, markdown


class InstagramDraftsTest(unittest.TestCase):
    def test_keeps_future_events_and_builds_tagged_links(self):
        now = datetime(2026, 12, 6, tzinfo=timezone.utc)
        payload = {"version": 1, "month": "2026-12", "events": [
            {"startsAt": "2026-12-04T09:00:00Z", "title": "過去の会"},
            {"startsAt": "2026-12-06T04:00:00Z", "title": "品川のカフェ会"},
            {"startsAt": "invalid", "title": "誤った日時"},
        ]}
        result = markdown(draft_events(payload, now))
        self.assertIn("12月6日 13:00", result)
        self.assertIn("utm_source=instagram", result)
        self.assertIn("品川のカフェ会", result)
        self.assertNotIn("過去の会", result)
        self.assertNotIn("誤った日時", result)

    def test_stale_month_outputs_no_dated_drafts(self):
        now = datetime(2026, 12, 6, tzinfo=timezone.utc)
        self.assertEqual(draft_events({"version": 1, "month": "2026-11"}, now), [])
        self.assertIn("日時入りの下書きはありません", markdown([]))
