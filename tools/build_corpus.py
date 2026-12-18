#!/usr/bin/env python3
"""
Turn a Kiwix Wikipedia ZIM (ideally a *_nopic_* one) into the text-only
shards the Car Thing reader loads.

    pip install libzim beautifulsoup4 lxml
    python3 build_corpus.py wikipedia_en-simple_all_nopic_2026-09.zim ../app/data

Each shard is a small .js file (window.WIKI_SHARD(n, [[title, body], ...])),
so the reader can load it with a <script> tag. That works from file:// and
from a local web server, with no fetch() permissions needed. Each body is
deflate-compressed and base64-encoded (about a third of the raw size);
the reader inflates one article at a time with fflate.

--budget-mb caps the total size of the data folder. If the articles don't
all fit, a random subset that fits is kept.

Kept:   headings, paragraphs, lists, block quotes, bold/italic.
Dropped: images, tables, infoboxes, navboxes, references, footnote markers,
         links (text kept), and everything from "References"/"See also"/
         "External links"/"Other websites" onward.
"""
import argparse
import base64
import zlib
import html
import json
import os
import posixpath
from urllib.parse import unquote
import random
import re
import sys
import time

from bs4 import BeautifulSoup, NavigableString, Tag
from bs4.element import Comment, Declaration, Doctype, ProcessingInstruction, CData
from libzim.reader import Archive

STOP_SECTIONS = {
    "references", "see also", "external links", "other websites",
    "notes", "further reading", "sources", "bibliography", "citations",
    "footnotes", "related pages", "gallery", "notes and references",
}
DROP_TAGS = ["table", "figure", "img", "picture", "video", "audio", "style",
             "script", "noscript", "sup", "math", "svg", "map", "link", "meta",
             "template", "button", "input"]
DROP_CLASSES = re.compile(
    r"(infobox|navbox|vertical-navbox|reflist|references|mw-references|"
    r"mw-editsection|hatnote|dablink|metadata|ambox|thumb|gallery|"
    r"noprint|sistersitebox|toc|mw-empty-elt|portal|shortdescription)")
BLOCKS = {"p", "h2", "h3", "ul", "ol", "blockquote", "dl"}
SKIP_TITLE = re.compile(r"(\(disambiguation\)$|^List of |^Lists of |^Index of )")


# Set per article by main(): turns an <a href> into the target article's
# canonical ZIM path (following redirects), or None for external/missing.
RESOLVE = lambda href: None


def inline(node):
    """Render a node's inline content as escaped text, keeping <b>/<i> and
    internal links (as <a data-p="path"> placeholders, finalised later)."""
    out = []
    for c in node.children:
        if isinstance(c, (Comment, Declaration, Doctype, ProcessingInstruction, CData)):
            continue  # hidden editor notes (<!-- ... -->) and other non-text
        if isinstance(c, NavigableString):
            out.append(html.escape(str(c), quote=False))
        elif isinstance(c, Tag):
            if c.name in ("b", "strong"):
                t = inline(c)
                out.append(f"<b>{t}</b>" if t.strip() else t)
            elif c.name in ("i", "em", "cite", "var"):
                t = inline(c)
                out.append(f"<i>{t}</i>" if t.strip() else t)
            elif c.name == "a":
                t = inline(c)
                target = RESOLVE(c.get("href", "")) if t.strip() else None
                if target:
                    out.append(f'<a data-p="{html.escape(target, quote=True)}">{t}</a>')
                else:
                    out.append(t)
            elif c.name == "br":
                out.append(" ")
            elif c.name in ("ul", "ol", "dl"):
                continue  # nested lists are emitted separately
            else:
                out.append(inline(c))
    return "".join(out)


def tidy(s):
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([,.;:!?)])", r"\1", s)
    s = re.sub(r"\(\s*\)", "", s)
    return s


def clean_article(raw_html):
    soup = BeautifulSoup(raw_html, "lxml")
    body = soup.body or soup
    for t in body.find_all(DROP_TAGS):
        t.decompose()
    for t in body.find_all(class_=DROP_CLASSES):
        t.decompose()
    for t in body.find_all(string=lambda x: isinstance(x, Comment)):
        t.extract()
    for t in body.find_all(lambda tag: tag.has_attr("hidden") or
                           re.search(r"display\s*:\s*none", tag.get("style", "") or "")):
        t.decompose()

    parts, chars = [], 0
    for el in body.find_all(list(BLOCKS) + ["h4", "li", "dd", "dt"]):
        # Only take the outermost block; list items are handled by their list.
        if el.name in ("li", "dd", "dt"):
            continue
        if el.find_parent(["blockquote"]) and el.name != "blockquote":
            continue
        if el.name in ("ul", "ol", "dl") and el.find_parent(["li", "dd"]):
            continue
        if el.name == "p" and el.find_parent(["li", "dd"]):
            continue

        if el.name in ("h2", "h3", "h4"):
            title = tidy(el.get_text(" "))
            if title.lower() in STOP_SECTIONS:
                if el.name == "h2":
                    break
                continue
            tag = "h2" if el.name == "h2" else "h3"
            if title:
                parts.append(f"<{tag}>{html.escape(title, quote=False)}</{tag}>")
        elif el.name == "p":
            t = tidy(inline(el))
            if t:
                parts.append(f"<p>{t}</p>")
                chars += len(t)
        elif el.name == "blockquote":
            t = tidy(inline(el))
            if t:
                parts.append(f"<blockquote>{t}</blockquote>")
                chars += len(t)
        elif el.name in ("ul", "ol", "dl"):
            items = []
            for li in el.find_all(["li", "dd", "dt"]):
                t = tidy(inline(li))
                if t:
                    items.append(f"<li>{t}</li>")
                    chars += len(t)
            if items:
                tag = "ol" if el.name == "ol" else "ul"
                parts.append(f"<{tag}>{''.join(items)}</{tag}>")

    # Drop headings that ended up with nothing under them.
    kept = []
    for i, p in enumerate(parts):
        if p.startswith("<h"):
            nxt = parts[i + 1] if i + 1 < len(parts) else ""
            if not nxt or (nxt.startswith("<h2") or (p.startswith("<h3") and nxt.startswith("<h3"))):
                continue
        kept.append(p)
    return "".join(kept), chars


link_re = re.compile(r'<a data-p="([^"]*)">(.*?)</a>', re.S)


def unescape_attr(v):
    return html.unescape(v)


def make_resolver(zim, cur_path, cache):
    """Resolve a link from the article at cur_path to a canonical article path."""
    base = posixpath.dirname(cur_path)

    def resolve(href):
        if not href or "://" in href or href.startswith(("#", "mailto:", "//")):
            return None
        href = unquote(href.split("#", 1)[0].split("?", 1)[0])
        if not href:
            return None
        path = posixpath.normpath(posixpath.join(base, href)).lstrip("/")
        if path in cache:
            return cache[path]
        target = None
        try:
            if zim.has_entry_by_path(path):
                e = zim.get_entry_by_path(path)
                hops = 0
                while e.is_redirect and hops < 5:
                    e = e.get_redirect_entry(); hops += 1
                if not e.is_redirect:
                    target = e.path
        except Exception:
            target = None
        cache[path] = target
        return target

    return resolve


def main():
    global RESOLVE
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("zim")
    ap.add_argument("out", help="output folder, e.g. ../app/data")
    ap.add_argument("--shard-size", type=int, default=100, help="articles per shard file")
    ap.add_argument("--min-chars", type=int, default=600, help="skip stubs shorter than this")
    ap.add_argument("--max-chars", type=int, default=60000, help="trim very long articles")
    ap.add_argument("--limit", type=int, default=0, help="stop after N articles (for testing)")
    ap.add_argument("--seed", type=int, default=24)
    ap.add_argument("--budget-mb", type=float, default=1400, help="max size of the data folder in MB (default 1400)")
    ap.add_argument("--no-compress", action="store_true", help="store plain HTML (bigger, easier to debug)")
    args = ap.parse_args()

    zim = Archive(args.zim)
    os.makedirs(args.out, exist_ok=True)
    print(f"{args.zim}: {zim.article_count} articles listed", file=sys.stderr)

    articles, seen, t0, cache = [], 0, time.time(), {}
    for entry in zim.iter_efficient():
        if entry.is_redirect:
            continue
        try:
            item = entry.get_item()
        except Exception:
            continue
        if not item.mimetype.startswith("text/html"):
            continue
        title = entry.title or entry.path
        if SKIP_TITLE.search(title) or entry.path in ("index", "mainPage", "Main_Page"):
            continue
        seen += 1
        RESOLVE = make_resolver(zim, entry.path, cache)
        body, chars = clean_article(bytes(item.content).decode("utf-8", "replace"))
        if chars < args.min_chars or "may refer to" in body[:400]:
            continue
        if len(body) > args.max_chars:
            cut = body.rfind("</p>", 0, args.max_chars)
            body = body[: cut + 4] if cut > 0 else body[: args.max_chars]
        articles.append([entry.path, title, body])
        if len(articles) % 5000 == 0:
            print(f"  {len(articles)} kept / {seen} read  ({time.time()-t0:.0f}s)", file=sys.stderr)
        if args.limit and len(articles) >= args.limit:
            break

    raw_total = sum(len(t) + len(b) for _, t, b in articles)

    # Shuffle once so neighbours in a shard are unrelated.
    random.Random(args.seed).shuffle(articles)

    def encode(body):
        if args.no_compress:
            return body
        c = zlib.compressobj(9, zlib.DEFLATED, -15)  # raw deflate
        data = c.compress(body.encode("utf-8")) + c.flush()
        return base64.b64encode(data).decode("ascii")

    # Pick what fits the budget. Links are sized as if every one survives
    # with a 5-digit id, so the real total can only come out smaller.
    candidates = {path for path, _, _ in articles}
    budget = int(args.budget_mb * 1e6)
    chosen, used = [], 0
    for art in articles:
        est = link_re.sub(lambda m: f'<a data-i="00000">{m.group(2)}</a>'
                          if unescape_attr(m.group(1)) in candidates else m.group(2), art[2])
        size = len(json.dumps([art[1], encode(est)], ensure_ascii=False).encode("utf-8")) + 1
        if used + size > budget:
            continue  # try smaller ones; random order keeps this fair-ish
        chosen.append(art)
        used += size
    dropped = len(articles) - len(chosen)

    # Final ids, then turn placeholders into links only where the target made it in.
    ids = {path: i for i, (path, _, _) in enumerate(chosen)}
    links_kept = 0
    packed = []
    for path, title, body in chosen:
        def fix(m):
            nonlocal links_kept
            i = ids.get(unescape_attr(m.group(1)))
            if i is None:
                return m.group(2)
            links_kept += 1
            return f'<a data-i="{i}">{m.group(2)}</a>'
        packed.append([title, encode(link_re.sub(fix, body))])

    n = args.shard_size
    shards = (len(packed) + n - 1) // n
    total_bytes = 0
    for s in range(shards):
        chunk = packed[s * n:(s + 1) * n]
        js = f"WIKI_SHARD({s},{json.dumps(chunk, ensure_ascii=False, separators=(',', ':'))});\n"
        path = os.path.join(args.out, f"s{s:05d}.js")
        with open(path, "w", encoding="utf-8") as f:
            f.write(js)
        total_bytes += len(js.encode("utf-8"))

    def meta(k):
        try:
            return bytes(zim.get_metadata(k)).decode("utf-8")
        except Exception:
            return ""

    manifest = {
        "count": len(packed), "shardSize": n, "shards": shards,
        "enc": "text" if args.no_compress else "deflate-base64",
        "source": meta("Title") or os.path.basename(args.zim),
        "date": meta("Date"), "built": time.strftime("%Y-%m-%d"),
    }
    with open(os.path.join(args.out, "manifest.js"), "w", encoding="utf-8") as f:
        f.write(f"WIKI_MANIFEST={json.dumps(manifest, ensure_ascii=False)};\n")

    print(f"Done: {len(packed)} articles in {shards} shards, {total_bytes/1e6:.1f} MB "
          f"(plain text was {raw_total/1e6:.1f} MB) → {args.out}", file=sys.stderr)
    print(f"Links to other articles in the collection: {links_kept}", file=sys.stderr)
    if dropped:
        print(f"Note: {dropped} articles didn't fit in --budget-mb {args.budget_mb:g} and were left out.", file=sys.stderr)


if __name__ == "__main__":
    main()
