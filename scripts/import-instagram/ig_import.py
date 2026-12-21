#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
인스타그램 '내 정보 다운로드' 파일로 아카이브 데이터(사진·소개문)를 만드는 도구.

사용법은 같은 폴더의 README.md 참고. 요약:

  python3 -I scripts/import-instagram/ig_import.py match  --export ~/Downloads/instagram-depthend_gallery-...
  python3 -I scripts/import-instagram/ig_import.py photos --export ... [--only 200 201]
  python3 -I scripts/import-instagram/ig_import.py texts  --export ... [--only 200 201]
  python3 -I scripts/import-instagram/ig_import.py title  "〈전시명〉 개인전"
  python3 -I scripts/import-instagram/ig_import.py code   DZCKjLAGeau

- 내보내기 파일은 압축을 푼 폴더를 지정한다(남이 만든 데이터이므로 이 스크립트 폴더 안에 풀지 말 것).
- 작업 중간 결과는 저장소 루트의 .ig-work/ 에 저장된다(.gitignore 대상).
- 사람 판단이 들어간 예외 처리는 overrides.json 에 모아 둔다. 코드에 번호를 하드코딩하지 말 것.
- 사진 줄이기는 macOS 기본 도구 sips 를 쓴다.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(REPO, "scripts", "archive-data.json")
PHOTOS = os.path.join(REPO, "scripts", "archive_photos.json")
TEXTS = os.path.join(REPO, "scripts", "archive_texts.json")
IMG_DIR = os.path.join(REPO, "images", "archive")
WORK = os.path.join(REPO, ".ig-work")
OVR = json.load(open(os.path.join(HERE, "overrides.json"), encoding="utf-8"))

MAX_PHOTOS = 8
LONG_EDGE = "1000"
JPEG_QUALITY = "40"

# ---------------------------------------------------------------- 공통

B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
IG_EPOCH_MS = 1314220021721


def code_to_ts(code):
    """게시물 주소 코드(/p/코드/)에서 올린 시각(유닉스 초)을 계산한다."""
    code = code.split("/")[-1]
    n = 0
    for ch in code:
        n = n * 64 + B64.index(ch)
    return ((n >> 23) + IG_EPOCH_MS) / 1000


def fix_text(s):
    """내보내기 JSON의 한글 깨짐(UTF-8이 latin-1로 저장됨)을 되돌린다."""
    try:
        return s.encode("latin1").decode("utf8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return s


def load_export(base):
    """일반 게시물만 읽는다(릴스는 사이트에 쓰지 않음)."""
    path = os.path.join(base, "your_instagram_activity", "media", "posts_1.json")
    if not os.path.exists(path):
        sys.exit(f"posts_1.json 을 찾을 수 없음: {path}")
    posts = []
    for p in json.load(open(path)):
        med = p["media"]
        posts.append({
            "ts": min(m["creation_timestamp"] for m in med),
            "cap": fix_text(med[0].get("title", "")) or fix_text(p.get("title", "")),
            "uris": [m["uri"] for m in med],
        })
    posts.sort(key=lambda x: x["ts"])
    return posts


def load_entries():
    return {e["no"]: e for e in json.load(open(DATA, encoding="utf-8"))}


def save_json(path, obj, indent=1):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=indent)
        f.write("\n")


def date_of(ts):
    return datetime.date.fromtimestamp(ts)


def strip_brackets(s):
    return re.sub(r"[《》〈〉<>【】「」『』≪≫\[\]{}]", "", s)


# ---------------------------------------------------------------- 1. 게시물 ↔ 전시 짝짓기

STOP = set("개인전 첫 전시 그룹전 정기 졸업전 사진전 2인전 외 등 작가 공간 팝업 클래스 하는 모든 다시 Art 그래픽 "
           "각자의 Exhibition 개인 그룹 사진 대학교 학과 동아리 갤러리 우리 the The of in In".split())


def period_range(period):
    m = re.findall(r"(\d{4})\.(\d{2})(?:\.(\d{2}))?", period)
    y, mo, d = m[0]
    s = datetime.date(int(y), int(mo), int(d or 1))
    e2 = re.search(r"–(\d{2})\.(\d{2})", period)
    e = datetime.date(int(y), int(e2.group(1)), int(e2.group(2))) if e2 else s + datetime.timedelta(days=30)
    if e < s:
        e = e.replace(year=e.year + 1)
    return s, e


def keywords(e):
    s = strip_brackets(e["title"] + " " + e["artist"])
    s = re.sub(r"[(),·:]", " ", s)
    return [w for w in s.split() if len(w) >= 2 and w not in STOP]


GALLERY_PROMO = re.compile(r"열려\s?있습니다|대관 안내|대관 가능|대관 문의|작가\s?모집|작가\s?공모|그룹전 매칭|전시 공모")


def nearest_post(posts, ts):
    best = min(range(len(posts)), key=lambda i: abs(posts[i]["ts"] - ts))
    return best, abs(posts[best]["ts"] - ts)


def cmd_match(args):
    posts = load_export(args.export)
    entries = load_entries()
    groups = {n: [] for n in entries}
    used = {}
    # 대표 게시물: 주소 코드의 시각으로 찾는다
    for n, e in entries.items():
        if not e.get("insta") or e["insta"].startswith("reel/"):
            continue
        i, diff = nearest_post(posts, code_to_ts(e["insta"]))
        if diff <= 300:
            groups[n].append(i)
            used[i] = n
    # 나머지 게시물: 본문 키워드 + 기간 근처
    drop = {int(t) for t in OVR["match"]["drop_post_ts"]}
    force = {int(t): n for t, n in OVR["match"]["assign_post_ts"].items()}
    unassigned = []
    for i, p in enumerate(posts):
        if i in used or p["ts"] in drop:
            continue
        if p["ts"] not in force and GALLERY_PROMO.search(p["cap"]):
            continue  # 갤러리 대관 안내·작가 공모 게시물
        if p["ts"] in force:
            groups[force[p["ts"]]].append(i)
            continue
        dt = date_of(p["ts"])
        cap = p["cap"].lower()
        scored = []
        for n, e in entries.items():
            hit = [w for w in keywords(e) if w.lower() in cap]
            if not hit:
                continue
            s, en = period_range(e["period"])
            if s - datetime.timedelta(days=45) <= dt <= en + datetime.timedelta(days=14):
                scored.append((len(hit), n))
        scored.sort(reverse=True)
        if len(scored) == 1 or (len(scored) > 1 and scored[0][0] > scored[1][0]):
            groups[scored[0][1]].append(i)
        else:
            unassigned.append(i)
    os.makedirs(WORK, exist_ok=True)
    out = {str(n): [posts[i]["ts"] for i in sorted(v, key=lambda i: posts[i]["ts"])] for n, v in groups.items()}
    save_json(os.path.join(WORK, "groups.json"), out)
    print(f"전시 {len(entries)}건 / 게시물 {len(posts)}개 / 짝지은 게시물 {sum(len(v) for v in out.values())}개")
    missing = [n for n, v in groups.items() if not v]
    if missing:
        print("게시물을 못 찾은 전시:", ", ".join(map(str, missing)))
    print(f"\n짝이 없는 게시물 {len(unassigned)}개 (대관 안내·공모 등이면 무시, 전시 게시물이면 overrides.json 의 match.assign_post_ts 에 추가):")
    for i in unassigned:
        p = posts[i]
        print(f"  ts={p['ts']}  {date_of(p['ts'])}  {p['cap'][:70]!r}")


def load_groups(posts):
    path = os.path.join(WORK, "groups.json")
    if not os.path.exists(path):
        sys.exit("먼저 match 를 실행하세요.")
    by_ts = {p["ts"]: i for i, p in enumerate(posts)}
    return {int(n): [by_ts[t] for t in v if t in by_ts] for n, v in json.load(open(path)).items()}


def targets(args, existing):
    if args.only:
        return [int(x) for x in args.only]
    return [n for n in sorted(load_entries()) if not existing.get(str(n))]


# ---------------------------------------------------------------- 2. 사진

def ahash(path, tmp):
    """8x8 평균 해시(같은 사진이 여러 게시물에 다시 올라간 경우를 거르기 위함)."""
    out = os.path.join(tmp, hashlib.md5(path.encode()).hexdigest() + ".bmp")
    subprocess.run(["sips", "-s", "format", "bmp", "-z", "8", "8", path, "--out", out], capture_output=True, check=True)
    d = open(out, "rb").read()[-192:]
    g = [d[i] + d[i + 1] + d[i + 2] for i in range(0, 192, 3)]
    m = sum(g) / 64
    return sum(1 << i for i, v in enumerate(g) if v > m)


def short_artist(artist):
    """대체 텍스트용: 이름이 4명 이상이면 '첫 이름 외 N명'으로 줄인다."""
    if artist in ("—", ""):
        return ""
    group, _, names = artist.rpartition(" · ")
    people = [x.strip() for x in names.split(",") if x.strip()]
    if len(people) >= 4:
        names = f"{people[0]} 외 {len(people) - 1}명"
    return (group + " " if group else "") + names


def alt_text(e, k):
    who = short_artist(e["artist"])
    who = who + " " if who else ""
    return f"성수 뎁센드 갤러리 {e['hall']} {who}{e['title']} 전시 사진 {k}"


IMG_EXT = (".jpg", ".jpeg", ".png", ".heic", ".webp")


def cmd_photos(args):
    if args.from_dir:
        if not args.only or len(args.only) != 1:
            sys.exit("--from-dir 는 --only 번호 하나와 함께 쓰세요.")
        files = sorted(f for f in os.listdir(args.from_dir) if f.lower().endswith(IMG_EXT))
        posts = [{"ts": 0, "cap": "", "uris": [os.path.join(args.from_dir, f) for f in files]}]
        groups = {int(args.only[0]): [0]}
    else:
        posts = load_export(args.export)
        groups = load_groups(posts)
    entries = load_entries()
    photos = json.load(open(PHOTOS, encoding="utf-8"))
    tmp = os.path.join(WORK, "hash")
    os.makedirs(tmp, exist_ok=True)
    for n in targets(args, {k: v.get("photos") for k, v in photos.items()}):
        e = entries[n]
        seen, pick = [], []
        for i in groups.get(n, []):
            for u in posts[i]["uris"]:
                if not u.lower().endswith(IMG_EXT):
                    continue
                src = u if args.from_dir else os.path.join(args.export, u)
                h = ahash(src, tmp)
                if any(bin(h ^ s).count("1") <= 4 for s in seen):
                    continue
                seen.append(h)
                pick.append(src)
                if len(pick) >= MAX_PHOTOS:
                    break
            if len(pick) >= MAX_PHOTOS:
                break
        outdir = os.path.join(IMG_DIR, str(n))
        os.makedirs(outdir, exist_ok=True)
        for old in os.listdir(outdir):
            if old.endswith(".jpg"):
                os.remove(os.path.join(outdir, old))
        items = []
        for k, src in enumerate(pick, 1):
            dst = os.path.join(outdir, f"{k}.jpg")
            subprocess.run(["sips", "-Z", LONG_EDGE, "-s", "format", "jpeg", "-s", "formatOptions", JPEG_QUALITY,
                            src, "--out", dst], capture_output=True, check=True)
            items.append({"src": f"/images/archive/{n}/{k}.jpg", "alt": alt_text(e, k)})
        photos[str(n)] = {
            "instagram": e.get("insta", ""),
            "post_dates": [] if args.from_dir else [str(date_of(posts[i]["ts"])) for i in groups.get(n, [])],
            "photos": items,
        }
        print(f"No.{n}: 사진 {len(items)}장")
    save_json(PHOTOS, dict(sorted(photos.items(), key=lambda kv: int(kv[0]))))


# ---------------------------------------------------------------- 3. 소개문·작가노트

LOG = re.compile(r"(일시|일정|기간|날짜|장소|위치|주소|시간|운영|관람|오프닝|opening|open|close|참여\s*작가|참여작가|작가\s*:|기획|주최|주관|후원|협찬|포스터|디자인|문의|입장|무료|예약|DM|오시는|전시명|전시 제목|Artist\s*:|Date|Place|Time|Venue|Hours|period|📍|⏰|🗓|📅|⏱|🕐|✔️|→|•••|Poster|feature works|Copyright|All rights|instagram|인스타그램|링크|프로필)", re.I)
PROMO = re.compile(r"(뎁센드|덮센드|뎁드|갤러리에서|갤러리 전시|이번주|이번 주|오늘까지|내일부터|많은 관심|관심 부탁|방문해|들러|놀러|오세요|만\.관\.부|진행\s*중|진행됩니다|문의)")
HEAD = re.compile(r"^\s*[\[【《<〈(▫️▪️■□◼︎•·\-–—*#✷✦♦︎]*\s*(작가\s*노트|작가노트|작가의\s*말|artist'?s?\s*note|artist statement|작가\s*소개|전시\s*소개|전시소개|전시\s*서문|서문|기획\s*의도|기획의도|기획\s*글|prologue|intro|짧은\s*글|about)\s*[\]】》>〉):]*\s*$", re.I)
SENT_END = re.compile(r"(다|요|까|죠|네|오)[.!?…]*\s*$|[.!?…]\s*$")


def clean_caption(c):
    """본문에서 안내·홍보 문구를 빼고 소개 글만 남긴다. 제목 줄은 '##제목'으로 표시."""
    c = re.sub(r"#\S+", "", c)
    out = []
    for ln in c.split("\n"):
        s = ln.strip()
        if not s:
            out.append("")
            continue
        if re.fullmatch(r"[\s@\w._]*@[\w._]+[\s@\w._]*", s) and len(s) < 80:
            continue
        if re.fullmatch(r"[\W_ーー—–\-=~·•]{3,}", s):
            continue
        s = re.sub(r"^[\-–—*·•\s]*(작가\s*노트|작가노트)[\-–—*·•\s]*(@[\w._]+)?\s*$", r"작가노트", s)
        if HEAD.match(s):
            out.append("##" + HEAD.match(s).group(1).strip())
            continue
        if re.fullmatch(r"[\W_ㅡ]{1,5}", s):
            continue
        hg = len(re.findall(r"[가-힣]", s))
        sent = bool(SENT_END.search(s))
        if hg < 8 and not sent and re.fullmatch(r"[\d\s./:~\-–—()월일년요ㄱ-ㅎ가-힣A-Za-z,]{0,40}", s) \
                and re.search(r"\d{1,2}\s*[./:]\s*\d{1,2}", s):
            continue  # 날짜·시간 줄
        if re.search(r"(am|pm|AM|PM)\b", s) and len(s) < 40:
            continue
        if re.search(r"(성동구|성수동\d가|뚝섬로|광나루로|B1\b)", s) and len(s) < 60:
            continue
        if re.search(r"뎁센드|뎁드", s) and re.search(r"(진행|소개|방문|관람|열립|열린|오픈|준비|참고)", s):
            continue
        toks = s.split()
        if 2 <= len(toks) <= 12 and all(re.fullmatch(r"[가-힣]{2,4}[,·]?", t) for t in toks):
            continue  # 이름 나열
        if len(s) < 35 and re.search(r"(개인전|그룹전|단체전|사진전|展|전시회|Exhibition|EXHIBITION)", s) \
                and not re.search(r"[다요]\.?$", s):
            continue
        if len(s) < 60 and LOG.search(s) and not sent \
                and (re.search(r"[:：|]", s) or re.match(r"^[^\w\s]", s) or (len(s) < 25 and hg < 6)):
            continue
        if s.startswith("@") or re.match(r"^[\W_]*(참여\s*작가|작가|제작|홍보|기획|디자인|촬영|후원)\s*[:|：]", s):
            continue
        if re.search(r"https?://|naver\.me|\.com\b|\.xyz\b", s) and len(s) < 80:
            continue
        if re.search(r"휴무|출구|주차|예약제|오프닝|입장료|작가\s*상주|상이(하|한|할|합)|DM|문의|이벤트|무료로|네컷", s) and len(s) < 120:
            continue
        if re.search(r"[｜|]", s) and len(s) < 80:
            continue
        if re.match(r"^(Photo|Project by|video edit|photographer|Poster|Designed)", s, re.I):
            continue
        if len(s) < 90 and PROMO.search(s):
            continue
        if re.fullmatch(r"[A-Z][a-z]+(\s[A-Z][a-z]+){1,2}", s):
            continue  # 영문 이름 나열
        out.append(s)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


def prose_len(t):
    return len(re.sub(r"##.*", "", t).replace("\n", ""))


def title_core(title):
    m = re.search(r"《(.+?)》", title)
    return m.group(1) if m else None


def unify_mentions(title, text):
    """본문 속 전시명을 《》로 통일(따옴표 강조는 건드리지 않음)."""
    c = title_core(title)
    if not c:
        return text
    o, cl = "〈<【「『≪[《", "〉>】」』≫]》"
    pat = r"(\{\{|[" + re.escape(o) + r"])\s*" + re.escape(c) + r"\s*(\}\}|[" + re.escape(cl) + r"])"
    return re.sub(pat, lambda m: "《" + m.group(0)[len(m.group(1)):len(m.group(0)) - len(m.group(2))].strip() + "》",
                  text, flags=re.I)


def build_text(n, e, caps, ov):
    cands = [clean_caption(c) for c in caps]
    best = max(cands, key=prose_len) if cands else ""
    tt = re.sub(r"[〈〉《》【】<>\[\]「」『』\s]", "", e["title"])
    lines = [l for l in best.split("\n")
             if not (re.sub(r"[〈〉《》【】<>\[\]「」『』\s]", "", l) == tt
                     or (len(l) < 40 and tt and tt[:8] in re.sub(r"[〈〉《》【】<>\[\]「」『』\s]", "", l)))]
    best = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    raw, cur = [], ["본문", []]
    for l in best.split("\n"):
        if l.startswith("##"):
            if "".join(cur[1]).strip():
                raw.append(cur)
            cur = [l[2:], []]
        else:
            cur[1].append(l)
    if "".join(cur[1]).strip():
        raw.append(cur)
    key = str(n)
    names = set(re.findall(r"[가-힣]{2,4}", e["artist"]))
    secs = []
    for h, body in raw:
        if h in ov["drop_section"].get(key, []):
            continue
        b = "\n".join(body)
        if key in ov["cut_after"] and ov["cut_after"][key] in b:
            b = b.split(ov["cut_after"][key])[0]
        kept = []
        for l in b.split("\n"):
            if any(l.strip().startswith(x) or (x == "(@" and x in l) for x in ov["drop_line"].get(key, [])):
                continue
            l2 = re.sub(r"\(\s*@[\w.]+\s*,\s*", "(", l.replace("\u200b", ""))
            l2 = re.sub(r"\s*@[\w.]+", "", l2).rstrip()
            toks = [x for x in re.split(r"[,\s·/]+", l2) if x]
            if names and len(toks) >= 2 and all(x in names for x in toks):
                continue  # 작가 칸에 이미 있는 이름 목록
            if l.strip() and not l2.strip():
                continue
            kept.append(l2)
        b = re.sub(r"\n{3,}", "\n\n", "\n".join(kept)).strip()
        for a, c in ov["replace"].get(key, []):
            b = b.replace(a, c)
        if len(b.replace("\n", "")) < 20:
            continue
        label = "작가 노트" if re.search(r"작가|artist", h, re.I) else "전시 소개"
        b = unify_mentions(e["title"], b)
        if secs and secs[-1]["label"] == label:
            secs[-1]["text"] += "\n\n" + b
        else:
            secs.append({"label": label, "text": b})
    if key in ov["prepend"] and secs:
        secs[0]["text"] = ov["prepend"][key] + "\n\n" + secs[0]["text"]
    if int(key) in ov["no_text"] or sum(len(s["text"]) for s in secs) < 30:
        return None
    return secs


def cmd_texts(args):
    if args.caption_file:
        if not args.only or len(args.only) != 1:
            sys.exit("--caption-file 은 --only 번호 하나와 함께 쓰세요.")
        posts = [{"ts": 0, "cap": open(args.caption_file, encoding="utf-8").read(), "uris": []}]
        groups = {int(args.only[0]): [0]}
    else:
        posts = load_export(args.export)
        groups = load_groups(posts)
    entries = load_entries()
    texts = json.load(open(TEXTS, encoding="utf-8"))
    ov = OVR["texts"]
    todo = targets(args, texts)
    review = ["# 소개문·작가노트 검수용 (사이트 반영 전 확인)\n"]
    for n in todo:
        e = entries[n]
        secs = build_text(n, e, [posts[i]["cap"] for i in groups.get(n, [])], ov)
        if secs:
            texts[str(n)] = secs
        else:
            texts.pop(str(n), None)
        review.append(f"\n## No.{n} {e['title']}\n{e['period']} · {e['hall']} · {e['artist']}\n")
        for s in secs or []:
            review.append(f"\n**{s['label']}**\n\n{s['text']}\n")
        if not secs:
            review.append("\n(본문에 소개 글 없음)\n")
        print(f"No.{n}: {'글 ' + str(sum(len(s['text']) for s in secs)) + '자' if secs else '글 없음'}")
    save_json(TEXTS, dict(sorted(texts.items(), key=lambda kv: int(kv[0]))))
    os.makedirs(WORK, exist_ok=True)
    path = os.path.join(WORK, "texts_review.md")
    open(path, "w", encoding="utf-8").write("".join(review))
    print(f"\n검수용 파일: {path}")


# ---------------------------------------------------------------- 보조 명령

PAIRS = [("〈", "〉"), ("【", "】"), ("「", "」"), ("『", "』"), ("≪", "≫"), ("<", ">"), ("{{", "}}"), ("[", "]"),
         ("◑ ", " ◐"), ("'", "'")]


def unify_title(t):
    """전시명 괄호를 《》로 통일. 괄호가 없으면 전체를 《》로 감싼다(사이트 규칙)."""
    if "《" in t:
        return t
    for a, b in PAIRS:
        if a in t and b in t and t.index(a) < t.rindex(b):
            return re.sub(re.escape(a) + r"\s*(.+?)\s*" + re.escape(b), lambda m: "《" + m.group(1) + "》", t, count=1)
    return "《" + t.strip() + "》"


def cmd_title(args):
    print(unify_title(args.text))


def cmd_code(args):
    ts = code_to_ts(args.code)
    print(f"{args.code} → {datetime.datetime.fromtimestamp(ts):%Y-%m-%d %H:%M:%S} (유닉스 {int(ts)})")


def main():
    ap = argparse.ArgumentParser(description="인스타그램 내보내기 → 아카이브 데이터")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("match", cmd_match), ("photos", cmd_photos), ("texts", cmd_texts)):
        p = sub.add_parser(name)
        p.add_argument("--export", required=(name == "match"), help="압축을 푼 내보내기 폴더")
        if name != "match":
            p.add_argument("--only", nargs="+", help="이 번호만 다시 만들기(기본: 아직 없는 전시만)")
        if name == "photos":
            p.add_argument("--from-dir", help="내보내기 대신 이 폴더의 사진 파일 사용(파일 이름순)")
        if name == "texts":
            p.add_argument("--caption-file", help="내보내기 대신 게시물 본문을 붙여 넣은 텍스트 파일 사용")
        p.set_defaults(fn=fn)
    p = sub.add_parser("title")
    p.add_argument("text")
    p.set_defaults(fn=cmd_title)
    p = sub.add_parser("code")
    p.add_argument("code")
    p.set_defaults(fn=cmd_code)
    args = ap.parse_args()
    for k in ("export", "from_dir", "caption_file"):
        if getattr(args, k, None):
            setattr(args, k, os.path.abspath(os.path.expanduser(getattr(args, k))))
    if args.cmd in ("photos", "texts") and not (args.export or getattr(args, "from_dir", None)
                                                or getattr(args, "caption_file", None)):
        sys.exit("--export 또는 --from-dir/--caption-file 중 하나가 필요합니다.")
    args.fn(args)


if __name__ == "__main__":
    main()
