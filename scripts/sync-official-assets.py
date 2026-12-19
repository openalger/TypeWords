#!/usr/bin/env python3
"""Download the official TypeWords dictionary assets for self-hosting.

Sources:
  - https://files.typewords.cc/list/{word,article,recommend_word,recommend_article}.json
  - https://files.typewords.cc/dicts/{language}/{word|article}/{url}
  - https://files.typewords.cc/sound/article/... (article audio)
  - https://typewords.cc/imgs/covers/... (article covers)

Usage:
  python3 scripts/sync-official-assets.py --dest public
  python3 scripts/sync-official-assets.py --dest /home/ubuntu/services/typewords/static --workers 8
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request

FILES_BASE = "https://files.typewords.cc"
SITE_BASE = "https://typewords.cc"
LIST_NAMES = ("word", "article", "recommend_word", "recommend_article")
USER_AGENT = "Mozilla/5.0 (compatible; TypeWordsAssetSync/1.0)"


def fetch_bytes(url: str, timeout: int = 60, retries: int = 3) -> bytes:
    last_error: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"failed to download {url}: {last_error}")


def download_to(url: str, dest: pathlib.Path, force: bool = False) -> int:
    if dest.exists() and not force and dest.stat().st_size > 0:
        return dest.stat().st_size
    data = fetch_bytes(url)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    tmp.write_bytes(data)
    tmp.replace(dest)
    return len(data)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dest", default="public", help="output directory (default: public)")
    parser.add_argument("--files-base", default=FILES_BASE)
    parser.add_argument("--site-base", default=SITE_BASE)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--force", action="store_true", help="re-download existing files")
    args = parser.parse_args()

    dest = pathlib.Path(args.dest).resolve()
    dest.mkdir(parents=True, exist_ok=True)

    lists: dict[str, list[dict]] = {}
    for name in LIST_NAMES:
        url = f"{args.files_base}/list/{name}.json"
        raw = fetch_bytes(url)
        lists[name] = json.loads(raw)
        out = dest / "list" / f"{name}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(raw)
        print(f"list {name}: {len(lists[name])} entries -> {out}")

    jobs: list[tuple[str, pathlib.Path]] = []
    word_count = 0
    for item in lists["word"]:
        language = item.get("language") or "en"
        url = f"{args.files_base}/dicts/{language}/word/{item['url']}"
        jobs.append((url, dest / "dicts" / language / "word" / item["url"]))
        word_count += 1

    article_items: list[dict] = []
    for item in lists["article"]:
        language = item.get("language") or "en"
        url = f"{args.files_base}/dicts/{language}/article/{item['url']}"
        target = dest / "dicts" / language / "article" / item["url"]
        jobs.append((url, target))
        article_items.append({"item": item, "language": language, "target": target})

    for cover in {item.get("cover") for item in lists["article"] if item.get("cover")}:
        rel = cover.lstrip("/")
        jobs.append((args.site_base + "/" + urllib.parse.quote(rel, safe="/"), dest / rel))

    total_bytes = 0
    done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(download_to, url, target, args.force): target for url, target in jobs}
        for future in concurrent.futures.as_completed(futures):
            target = futures[future]
            try:
                total_bytes += future.result()
                done += 1
                if done % 20 == 0 or done == len(jobs):
                    print(f"dicts/covers: {done}/{len(jobs)} ({total_bytes / 1024 / 1024:.1f} MB)", flush=True)
            except Exception as exc:  # noqa: BLE001
                print(f"ERROR {target}: {exc}", file=sys.stderr)
                return 1

    audio_jobs: dict[str, pathlib.Path] = {}
    for meta in article_items:
        data = json.loads(meta["target"].read_text(encoding="utf-8"))
        for article in data:
            audio_src = article.get("audioSrc")
            if not audio_src:
                continue
            rel = audio_src.lstrip("/")
            if rel not in audio_jobs:
                audio_jobs[rel] = dest / rel

    audio_bytes = 0
    audio_done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {
            pool.submit(
                download_to,
                args.files_base + "/" + urllib.parse.quote(rel, safe="/"),
                target,
                args.force,
            ): target
            for rel, target in audio_jobs.items()
        }
        for future in concurrent.futures.as_completed(futures):
            target = futures[future]
            try:
                audio_bytes += future.result()
                audio_done += 1
                if audio_done % 25 == 0 or audio_done == len(audio_jobs):
                    print(f"audio: {audio_done}/{len(audio_jobs)} ({audio_bytes / 1024 / 1024:.1f} MB)", flush=True)
            except Exception as exc:  # noqa: BLE001
                print(f"ERROR {target}: {exc}", file=sys.stderr)
                return 1

    print(
        f"done: {word_count} word dicts, {len(article_items)} article dicts, "
        f"{len(audio_jobs)} audio files, total {total_bytes + audio_bytes} bytes -> {dest}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
