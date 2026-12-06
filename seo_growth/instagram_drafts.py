"""Weekly Instagram drafts based on public, upcoming event data."""
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .audit import fetch
from .report import text

FEED = "https://unity-analytics.vercel.app/api/public/events"
LANDING = "https://nyokki519.github.io/unityHP/events/"
JAPAN = ZoneInfo("Asia/Tokyo")


def draft_events(payload, now):
    upcoming = []
    if payload.get("version") != 1 or payload.get("month") != now.astimezone(JAPAN).strftime("%Y-%m"):
        return upcoming

    for row in payload.get("events", []):
        try:
            start = datetime.fromisoformat(row["startsAt"].replace("Z", "+00:00"))
            title = " ".join(row["title"].split())
        except (AttributeError, KeyError, TypeError, ValueError):
            continue
        if start.tzinfo is not None and start > now and 0 < len(title) <= 180:
            upcoming.append((start.astimezone(JAPAN), title))
    return sorted(set(upcoming))[:3]


def markdown(events):
    lines = [
        "# Unity Instagram 投稿下書き",
        "",
        "## プロフィール用リンク",
        "",
        LANDING + "?utm_source=instagram&utm_medium=social&utm_campaign=profile",
        "",
        "## ストーリーズのリンクスタンプ",
        "",
        LANDING + "?utm_source=instagram&utm_medium=social&utm_campaign=story",
        "",
    ]
    if not events:
        lines.append("掲載できる今月の開催予定を取得できませんでした。日時入りの下書きはありません。")
    for start, title in events:
        when = f"{start.month}月{start.day}日 {start:%H:%M}"
        lines.extend([
            f"## {when} · {text(title)}",
            "",
            f"東京・品川を中心に活動するUnityのイベント案内 ☕ {when}開催予定の「{text(title)}」。",
            "集合場所・参加費・募集状況は、プロフィールの「イベント開催予定」から各回の募集ページをご確認ください。",
            "",
        ])
    lines.extend([
        "公開前に募集状況を確認してください。写真や動画は公開同意を確認済みの実際の活動素材を使い、代替テキストにはその写真に写っている内容を記載します。",
        "",
        "週報のInstagram経由の訪問数と申込フォームへの遷移数で、導線を確認します。現行の集計ではプロフィールとストーリーズの区別は行いません。",
    ])
    return "\n".join(lines) + "\n"


def main():
    now = datetime.now(JAPAN)
    try:
        status, _, raw = fetch(FEED, max_bytes=150_000)
        payload = json.loads(raw) if status == 200 else {}
        events = draft_events(payload, now)
    except (OSError, TypeError, ValueError):
        events = []
    output = Path("instagram-drafts.md")
    output.write_text(markdown(events))
    print(f"Instagram drafts generated: {len(events)}")


if __name__ == "__main__":
    main()
