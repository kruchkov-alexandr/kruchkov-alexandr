#!/usr/bin/env python3
"""Refresh the "Latest posts" block in README.md from the blog RSS feed."""
import html
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

FEED = "https://kruchkov-alexandr.github.io/blog/index.xml"
COUNT = 5
START, END = "<!-- LATEST-POSTS:START -->", "<!-- LATEST-POSTS:END -->"


def first_line(description: str) -> str:
    text = re.sub(r'<a [^>]*tags/[^>]*>[^<]*</a>', "", description)  # drop hashtags
    text = html.unescape(re.sub(r"<[^>]+>", "\n", text))
    line = next((l.strip() for l in text.splitlines() if l.strip()), "")
    return line if len(line) <= 90 else line[:89].rsplit(" ", 1)[0] + "…"


def main() -> int:
    with urllib.request.urlopen(FEED, timeout=30) as r:
        channel = ET.fromstring(r.read()).find("channel")
    lines = []
    for item in channel.findall("item")[:COUNT]:
        date = parsedate_to_datetime(item.findtext("pubDate")).strftime("%Y-%m-%d")
        title = first_line(item.findtext("description") or "") or item.findtext("title")
        title = title.replace("[", "\\[").replace("]", "\\]")
        lines.append(f"- {date} · [{title}]({item.findtext('link')})")
    readme = Path("README.md")
    text = readme.read_text(encoding="utf-8")
    block = START + "\n" + "\n".join(lines) + "\n" + END
    new = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, text, flags=re.S)
    if new != text:
        readme.write_text(new, encoding="utf-8")
        print("README updated")
    else:
        print("no changes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
