#!/usr/bin/env python3
"""Play the hearted songs (19, 22, 25, 27, 28) in the main listening-room player.

The publish workflow runs this after the session-download build, so the
whole-session MP3 and the advanced chapter downloads keep the exact build
they already had (the session builder already interleaves these songs).

Here the songs are added to the edition sequence itself, the same way the
RT 17/18 previews are: freshBeta items whose original file is played by the
main player element. The chapter timeline is built from that sequence, so
the timeline buttons jump straight to each song in the main player and
playback auto-advances into and out of every song in chapter order, with
no pop-up dialog. Chapters without a local file (15, 21, 23, 24, 26) are
not in the edition, so they keep opening on Suno as before.

It also moves the whole-session download into the Play / Share / Donate
button row as a matching fourth button, keeping the explanatory note and
the advanced-downloads link below the row.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

SONGS = [
    ("19", "Shepherds Beneath the Stars", "media/immanuel-19-shepherds-beneath-the-stars.mp3"),
    ("22", "The Star of the East", "media/immanuel-22-star-of-the-east.mp3"),
    ("25", "The Flight into Egypt", "media/immanuel-25-flight-into-egypt.mp3"),
    ("27", "Out of Egypt I Called My Son", "media/immanuel-27-out-of-egypt.mp3"),
    ("28", "Nazareth", "media/immanuel-28-nazareth.mp3"),
]
MARKER = "/*hearted-inline*/"
ANCHOR = "const betaTimeline=[];"


def duration(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)], text=True).strip()
    value = float(out)
    assert 30 < value < 900, (path, value)
    return value


def download_row(html):
    """Put the session download in the Play / Share / Donate row."""
    if "edition-session-download-button" in html:
        return html
    block = re.search(
        r'<div class="edition-session-download">(.*?)</div>', html, re.S)
    nav = re.search(
        r'(<nav[^>]*aria-label="Listen, download[^"]*"[^>]*>.*?)(</nav>)',
        html, re.S)
    if not block or not nav:
        print("download row anchors not found; leaving download as-is")
        return html
    inner = block.group(1)
    link = re.search(
        r'<a href="([^"]+)" download[^>]*>(Download current listening session[^<]*)</a>',
        inner)
    if not link:
        print("session download link not found; leaving download as-is")
        return html
    href, label = link.group(1), link.group(2).strip()
    notes = inner[link.end():].strip()
    button = (
        '<a class="edition-session-download-button" href="' + href
        + '" download aria-label="' + label
        + '" aria-describedby="session-download-note">'
        + '<span aria-hidden="true">\u2b07</span> MP3</a>')
    html = html[:block.start()] + (
        '<div class="edition-session-download">' + notes + "</div>"
    ) + html[block.end():]
    nav = re.search(
        r'(<nav[^>]*aria-label="Listen, download[^"]*"[^>]*>.*?)(</nav>)',
        html, re.S)
    html = html[:nav.end(1)] + button + html[nav.start(2):]
    style = (
        "<style>/* session download in the hero button row */"
        'nav[aria-label^="Listen, download"]{display:flex;flex-wrap:nowrap;'
        "gap:.6rem;align-items:stretch}"
        'nav[aria-label^="Listen, download"]>*{flex:1 1 0;min-width:0;'
        "min-height:3.25rem;box-sizing:border-box;white-space:nowrap}"
        ".edition-session-download-button{display:inline-flex;"
        "align-items:center;justify-content:center;gap:.45rem;"
        "padding:.8rem .5rem;border-radius:.65rem;background:#f2c078;"
        "color:#231407;font:inherit;font-weight:700;text-decoration:none;"
        "text-align:center}"
        ".edition-session-download-button:focus-visible{outline:3px solid #fff;"
        "outline-offset:2px}"
        "@media (max-width:560px){"
        'nav[aria-label^="Listen, download"]{gap:.4rem}'
        'nav[aria-label^="Listen, download"]>*{padding-inline:.3rem;'
        "font-size:.92rem}}"
        "</style>")
    if "</head>" in html:
        html = html.replace("</head>", style + "</head>", 1)
    print("session download moved into the button row")
    return html


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "public")
    module = root / "edition-rt17-18-previews.mjs"
    source = module.read_text()
    if MARKER in source:
        print("hearted songs already inline; nothing to do")
    else:
        assert source.count(ANCHOR) == 1, "betaTimeline anchor not found once"
        items = []
        for n, title, original in SONGS:
            path = root / original
            assert path.is_file(), path
            items.append({
                "n": n,
                "title": title,
                "duration": duration(path),
                "kind": "song",
                "status": "approved",
                "freshBeta": True,
                "artist": "CHANOKH",
                "takeNote": "\u2665 Hearted song \u00b7 plays in this player",
                "original": original,
            })
        push = (MARKER + "edition.push(..." + json.dumps(items)
                + ");edition.sort((a,b)=>a.n.localeCompare(b.n));\n")
        module.write_text(source.replace(ANCHOR, push + ANCHOR))
        print("hearted songs in main player:", ", ".join(n for n, _, _ in SONGS))
    index = root / "index.html"
    html = index.read_text()
    html = re.sub(r"(edition-rt17-18-previews\.mjs\?v=)[^\"']+",
                  r"\g<1>hearted-inline-1", html)
    html = html.replace(
        "\u266b Songs open on Suno; select Continue when the song is finished.",
        "\u2665 Hearted songs play in this player in sequence. "
        "\u266b Songs without a local file open on Suno; "
        "select Continue when the song is finished.")
    html = download_row(html); from immanuel_listening_groups import listening_groups; html = listening_groups(html)
    index.write_text(html)


if __name__ == "__main__":
    main()
