#!/usr/bin/env python3
"""The Homey Nest: fetch licensed real photos of PLACES around the stay into
assets/library/ and record them in assets/library/manifest.json.

For Corbett, Kaladhungi, Corbett Falls, Nainital, Bhimtal, Sattal, Naukuchiatal,
Kainchi Dham, Kumaon villages, Aipan art, birds, forest and seasonal scenes.
Never for the house itself (use assets/photos and assets/clips for that).

Two ways in:
  1) Wikimedia Commons search (licence read from the file's metadata):
       python3 tools/get_images.py commons "Corbett Falls Kaladhungi" --max 4 --tags corbett-falls,waterfall
  2) One direct photo from Unsplash or Pexels (found with WebSearch/WebFetch first):
       python3 tools/get_images.py url "https://images.unsplash.com/photo-XXXX?w=1600" \
           --page "https://unsplash.com/photos/..." --author "Name" --what "Sattal lake at dawn" --tags sattal,lake

Only these licences are accepted (anything else is skipped and reported):
  CC0, Public domain, CC BY 2.0/3.0/4.0, CC BY-SA 2.0/3.0/4.0, Unsplash License, Pexels License.
Hosts accepted for `url`: images.unsplash.com, images.pexels.com, upload.wikimedia.org.
Needs these hosts allowed for the workspace shell (claude.ai > Settings > Capabilities):
  commons.wikimedia.org, upload.wikimedia.org, thumb.wikimedia.org, images.unsplash.com, images.pexels.com
unsplash.com / pexels.com pages are read with WebFetch (not the shell) to find the direct image URL.
"""
import argparse, json, os, re, sys, datetime, urllib.error, urllib.parse, urllib.request
from io import BytesIO

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "assets", "library")
MAN = os.path.join(LIB, "manifest.json")
UA = {"User-Agent": "THNPostBot/1.0 (https://github.com/hrithik483/thehomeynest-reels)"}
OK_LIC = re.compile(r"^(cc0|public domain|pd|cc[- ]by(-sa)?[- ](2\.0|2\.5|3\.0|4\.0))", re.I)
OK_HOSTS = {"images.unsplash.com": "Unsplash License", "images.pexels.com": "Pexels License", "upload.wikimedia.org": None}


def load():
    if os.path.exists(MAN):
        return json.load(open(MAN))
    return []


def save(m):
    os.makedirs(LIB, exist_ok=True)
    json.dump(m, open(MAN, "w"), indent=2, ensure_ascii=False)


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
        return r.read(), r.headers.get("Content-Type", "")


def store(raw, slug):
    from PIL import Image
    im = Image.open(BytesIO(raw)).convert("RGB")  # re-saved below without EXIF / GPS
    im.thumbnail((1600, 1600))
    if min(im.size) < 700:
        raise ValueError(f"too small ({im.size[0]}x{im.size[1]})")
    os.makedirs(LIB, exist_ok=True)
    name = re.sub(r"[^a-z0-9]+", "-", slug.lower()).strip("-")[:60] + ".jpg"
    path = os.path.join(LIB, name)
    i = 2
    while os.path.exists(path):
        path = os.path.join(LIB, name[:-4] + f"-{i}.jpg"); i += 1
    im.save(path, quality=86)
    return os.path.relpath(path, ROOT), im.size


def strip_html(s):
    return re.sub(r"<[^>]+>", "", s or "").strip()


def commons(q, n, tags):
    api = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
        "gsrsearch": q + " filetype:bitmap", "gsrlimit": 25, "prop": "imageinfo",
        "iiprop": "url|extmetadata|size", "iiurlwidth": 1280})  # a standard Wikimedia thumbnail width
    try:
        data = json.loads(get(api)[0])
    except urllib.error.HTTPError as e:
        if e.code == 429:
            sys.exit("Commons is rate-limiting this workspace (HTTP 429). Skip Commons this run; "
                     "find photos with WebSearch/WebFetch on unsplash.com or pexels.com and use `url` mode.")
        raise
    if "error" in data:
        sys.exit("Commons API error: %s" % data["error"].get("info", data["error"]))
    pages = sorted(data.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    m = load(); have = {e["source_page"] for e in m}; added = 0
    for p in pages:
        if added >= n:
            break
        ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {})
        lic = strip_html(md.get("LicenseShortName", {}).get("value"))
        page = ii.get("descriptionurl")
        if not page or page in have:
            continue
        if not OK_LIC.match(lic):
            print("skip (licence):", lic, page); continue
        if ii.get("width", 0) < 900:
            print("skip (small):", page); continue
        author = strip_html(md.get("Artist", {}).get("value"))[:120]
        try:
            # Wikimedia asks bots to use standard thumbnail sizes (1280 px) rather than originals.
            # Thumbnails are served from thumb.wikimedia.org or upload.wikimedia.org: allow both.
            rel, size = store(get(ii.get("thumburl") or ii["url"])[0], p["title"].replace("File:", ""))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                save(m); sys.exit("Wikimedia is rate-limiting this workspace (HTTP 429): stopped. Kept %d new. "
                                  "Use `url` mode with Unsplash/Pexels for the rest of this run." % added)
            print("skip:", e, page); continue
        except Exception as e:
            print("skip:", e, page); continue
        attr = not lic.lower().startswith(("cc0", "public domain", "pd"))
        m.append({"file": rel, "source": "Wikimedia Commons", "source_page": page, "license": lic,
                  "author": author, "attribution_required": attr,
                  "credit": f"Photo: {author} / Wikimedia Commons, {lic}" if attr else "",
                  "what": strip_html(md.get("ImageDescription", {}).get("value"))[:200],
                  "tags": tags, "size": list(size), "added": str(datetime.date.today()), "used_in": [],
                  "checked": False})
        have.add(page); added += 1; print("added", rel, lic)
    save(m); print(f"{added} added")


def direct(url, page, author, what, tags):
    host = urllib.parse.urlparse(url).netloc
    if host not in OK_HOSTS:
        sys.exit(f"refused host {host}: only {', '.join(OK_HOSTS)}")
    if "plus.unsplash" in url or "premium" in url:
        sys.exit("refused: Unsplash+ / premium images are not free")
    lic = OK_HOSTS[host] or sys.exit("use `commons` for Wikimedia files so the licence is read")
    m = load()
    if any(e["source_page"] == page for e in m):
        sys.exit("already in library")
    rel, size = store(get(url)[0], what or page.rsplit("/", 1)[-1])
    m.append({"file": rel, "source": host.split(".")[1].title(), "source_page": page, "license": lic,
              "author": author, "attribution_required": False, "credit": "", "what": what, "tags": tags,
              "size": list(size), "added": str(datetime.date.today()), "used_in": [], "checked": False})
    save(m); print("added", rel)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("mode", choices=["commons", "url"]); a.add_argument("query_or_url")
    a.add_argument("--max", type=int, default=4); a.add_argument("--tags", default="")
    a.add_argument("--page", default=""); a.add_argument("--author", default=""); a.add_argument("--what", default="")
    x = a.parse_args(); tags = [t for t in x.tags.split(",") if t]
    if x.mode == "commons":
        commons(x.query_or_url, x.max, tags)
    else:
        if not x.page:
            sys.exit("--page (the photo's page URL) is required for the licence record")
        direct(x.query_or_url, x.page, x.author, x.what, tags)
