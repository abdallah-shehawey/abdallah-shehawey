#!/usr/bin/env python3
"""List my newest blog posts in README.md, between the two posts markers.

    python3 assets/update-posts.py

README.md is written only when the list really changed, so the daily run of
.github/workflows/refresh.yml commits nothing on the days I did not publish.
"""

import re
import urllib.error
import urllib.request
from email.utils import parsedate_to_datetime
from html import escape
from xml.etree import ElementTree

from data import FEED, POSTS
from kit import README

START, END = "<!-- posts:start -->", "<!-- posts:end -->"


def shorten(words, room=125):
    """Whole sentences if they fit, else as many whole words as do."""
    words = " ".join(words.split())
    if len(words) <= room:
        return words
    sentences = words[:room + 1].rsplit(". ", 1)
    return sentences[0] + "." if len(sentences) == 2 else words[:room].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def latest():
    request = urllib.request.Request(FEED, headers={"User-Agent": "profile-readme"})
    with urllib.request.urlopen(request, timeout=30) as reply:
        items = list(ElementTree.fromstring(reply.read()).iter("item"))
    posts = []
    for item in items:
        title, link, words, language, when = ((item.findtext(tag) or "").strip() for tag in ("title", "link", "description", "language", "pubDate"))
        if language == "en" and link.startswith("https://") and "/articles/" in link:
            posts.append((parsedate_to_datetime(when), title, link, words))
    return sorted(posts, reverse=True)[:POSTS]


def row(when, title, link, words):
    return f'''  <tr>
    <td width="900"><a href="{escape(link)}"><b>{escape(title, quote=False)}</b></a><br /><code>{when.day} {when:%b %Y}</code> <sub>{escape(shorten(words), quote=False)}</sub></td>
  </tr>'''


def main():
    try:
        posts = latest()
    except (urllib.error.URLError, TimeoutError) as error:
        return print(f"the feed did not answer, keeping the old list ({error})")
    if not posts:
        return print("no posts in the feed, keeping the old list")
    with open(README, encoding="utf-8") as fh:
        old = fh.read()
    table = "\n".join([START, "<table>", *(row(*post) for post in posts), "</table>", END])
    new = re.sub(f"{re.escape(START)}.*?{re.escape(END)}", lambda _: table, old, flags=re.S)
    if new == old:
        return print("no new posts")
    with open(README, "w", encoding="utf-8") as fh:
        fh.write(new)
    print(f"listed {len(posts)} posts, newest: {posts[0][1]}")


if __name__ == "__main__":
    main()
