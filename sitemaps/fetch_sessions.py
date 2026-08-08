#!/usr/bin/env python3
"""Download QCon AI Boston 2026 session pages listed in a URL file."""
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).parent
URL_FILE = HERE / "boston-ai-2026-sessions.txt"
OUT_DIR = HERE / "boston-2026"
DELAY = 1.0
RETRIES = 3
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"

OUT_DIR.mkdir(parents=True, exist_ok=True)
urls = [u.strip() for u in URL_FILE.read_text().splitlines() if u.strip()]

manifest, failures = [], []
for i, url in enumerate(urls, 1):
    parts = url.rstrip("/").split("/")
    kind, slug = parts[-3], parts[-1]          # .../<kind>/boston2026/<slug>
    dest = OUT_DIR / f"{kind}-{slug}.html"

    if dest.exists() and dest.stat().st_size > 0:
        print(f"[{i:>2}/{len(urls)}] skip (cached)  {dest.name}")
        manifest.append({"url": url, "file": dest.name, "kind": kind, "slug": slug,
                         "bytes": dest.stat().st_size, "status": "cached"})
        continue

    for attempt in range(1, RETRIES + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as resp:
                body = resp.read()
                code = resp.status
            dest.write_bytes(body)
            print(f"[{i:>2}/{len(urls)}] {code} {len(body):>6}B  {dest.name}")
            manifest.append({"url": url, "file": dest.name, "kind": kind, "slug": slug,
                             "bytes": len(body), "status": code})
            break
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as e:
            if attempt == RETRIES:
                print(f"[{i:>2}/{len(urls)}] FAILED  {url}  ({e})", file=sys.stderr)
                failures.append({"url": url, "error": str(e)})
            else:
                time.sleep(2 * attempt)
    time.sleep(DELAY)

(OUT_DIR / "manifest.jsonl").write_text(
    "".join(json.dumps(m) + "\n" for m in manifest))

print(f"\ndownloaded/cached: {len(manifest)}   failed: {len(failures)}")
for f in failures:
    print("  FAIL", f["url"], f["error"])
