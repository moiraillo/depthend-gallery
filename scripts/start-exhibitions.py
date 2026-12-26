#!/usr/bin/env python3
"""시작일이 된 전시의 "(예정)" 표시를 지우고 페이지를 다시 만든다.

.github/workflows/start-exhibitions.yml 이 매일 0시(한국 시간)에 실행한다.
직접 실행: python3 scripts/start-exhibitions.py [--today YYYY-MM-DD]

시작일 당일부터 지운다. 바뀔 전시가 없으면 아무 파일도 건드리지 않는다.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(REPO, "scripts", "archive-data.json")
PHOTOS = os.path.join(REPO, "scripts", "archive_photos.json")
SITEMAP = os.path.join(REPO, "sitemap.xml")
KST = timezone(timedelta(hours=9))
MARK = " (예정)"


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def start_date(entry):
    m = re.match(r"\s*(\d{4})\.(\d{1,2})\.(\d{1,2})", entry["period"])
    if not m:
        sys.exit(f"No.{entry['no']}: 기간에서 시작일을 읽을 수 없습니다: {entry['period']}")
    return date(*map(int, m.groups()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--today", type=date.fromisoformat, default=datetime.now(KST).date())
    today = ap.parse_args().today

    data = read(DATA)
    upcoming = [e for e in json.loads(data) if e["title"].endswith(MARK)]
    started = [e for e in upcoming if start_date(e) <= today]
    print(f"기준일 {today}: 예정 전시 {len(upcoming)}건, 시작한 전시 {len(started)}건")
    if not started:
        return

    photos, sitemap = read(PHOTOS), read(SITEMAP)
    paths = {"/archive"}
    for e in started:
        # 파일 형식을 유지하려고 JSON을 다시 쓰지 않고 해당 글자만 바꾼다.
        old = json.dumps(e["title"], ensure_ascii=False)
        new = json.dumps(e["title"][: -len(MARK)], ensure_ascii=False)
        if data.count(old) != 1:
            sys.exit(f"No.{e['no']}: 제목을 하나로 특정할 수 없습니다: {e['title']}")
        data = data.replace(old, new)
        photos = photos.replace(old[1:-1], new[1:-1])
        paths |= {f"/archive/{e['no']}", "/hall1" if e["hall"] == "1관" else "/hall2"}
        print(f"No.{e['no']} {e['title']} → 예정 표시 제거")

    for p in sorted(paths):
        sitemap, n = re.subn(
            rf"(\.com{p}</loc>\s*<lastmod>)[\d-]+", rf"\g<1>{today.isoformat()}", sitemap
        )
        if n != 1:
            sys.exit(f"sitemap.xml에서 {p} 항목을 찾지 못했습니다.")

    json.loads(data), json.loads(photos)
    write(DATA, data)
    write(PHOTOS, photos)
    write(SITEMAP, sitemap)
    subprocess.run([sys.executable, os.path.join(REPO, "scripts", "build-archive.py")], check=True)


if __name__ == "__main__":
    main()
