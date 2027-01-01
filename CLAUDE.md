# 뎁센드 갤러리 웹사이트 (Depthend Gallery)

## 기본 정보
- **라이브 URL**: https://www.depthend-gallery.com (커스텀 도메인, 2026-12-19 구매·연결 완료. apex `depthend-gallery.com`은 www로 리다이렉트. 기존 `depthend-gallery.vercel.app`도 계속 작동하나 정식 주소는 커스텀 도메인)
- **GitHub**: moiraillo/depthend-gallery
- **운영자**: 김민수 / moiraillo@gmail.com
- **위치**: 서울 성수동
- **1관**: 11평 / **2관**: 32평 (합계 43평)
- **전화**: 0507-1325-3176
- **오픈채팅**: https://open.kakao.com/o/sGlpZnBe
- **인스타그램**: @depthend_gallery

## 파일 구조
```
/
├── index.html       - 메인 페이지
├── hall1.html       - 뎁센드 1관 상세 (대관 안내 전면 확장관)
├── hall2.html       - 뎁센드 2관 상세 (대관 안내 전면 확장관)
├── location.html    - 오시는 길
├── archive.html     - 전시 아카이브 목록 (183건 텍스트 목록 + 관/유형/연도 필터). 행 목록은 `<!-- ARCHIVE_ROWS_START/END -->` 사이를 build-archive.py가 생성(수동 수정 금지), 그 바깥(헤더·필터·CSS·JS)만 손으로 편집
├── archive/{No}.html - 전시 상세 페이지 183개 (scripts/build-archive.py로 생성)
├── faq.html         - 자주 묻는 질문 25문항 (전체 FAQPage)
├── scripts/
│   ├── archive-data.json   - 전시 183건 영구 데이터 소스 (No/기간/관/전시명/작가/유형/인스타코드/소개). 전시명 괄호는 《》로 통일(2026-12-21)
│   ├── archive_photos.json - 전시별 사진 경로·대체 텍스트 (No를 키로, photos[].src/alt — src는 /images/archive/{No}/{n}.jpg 루트 상대경로)
│   ├── archive_texts.json  - 전시 소개문·작가 노트 167건(No를 키로, [{label, text}] — 186건 중 19건은 자료 없어 제외, 인스타그램 본문에서 그대로 발췌·요약·수정 금지)
│   ├── start-exhibitions.py - 시작일이 된 전시의 "(예정)"을 지우고 재생성(사이트맵 lastmod 포함). `.github/workflows/start-exhibitions.yml`이 매일 0시(한국 시간)에 실행해 main에 자동 커밋·배포
│   └── build-archive.py    - archive-data.json + archive_photos.json + archive_texts.json → archive/{No}.html 183개 + archive.html 목록 + hall1/hall2 "최근 전시" 섹션을 생성하는 빌드 스크립트 (재실행 가능)
├── sitemap.xml       - SEO 사이트맵 (189개 URL: 루트 6개 + 아카이브 상세 183개)
├── robots.txt        - 크롤러 설정 (Yeti 포함)
├── vercel.json        - Vercel 배포 설정 (redirects + rewrites, routes 금지)
├── .vercelignore       - 배포 제외 목록(CLAUDE.md, scripts/ — 사이트에 필요 없는 파일이 공개 URL로 노출되지 않도록 함, 2026-12-20 추가)
└── images/            - 실제 이미지 파일 (모든 페이지에서 <img src="images/...">로 직접 참조됨)
    └── archive/{No}/{n}.jpg - 전시 아카이브 사진 973장 (No당 최대 8장, 긴 변 1000px, 인스타그램 내보내기에서 선별)
```

**아카이브 데이터 갱신 방법**: 새 전시가 추가되면 `scripts/archive-data.json`에 항목을 추가(No/기간/관/전시명/작가·단체/유형/insta/desc — 전시명은 《》로 통일)하고, 사진이 있으면 `images/archive/{No}/`에 웹용으로 줄인 파일을 넣은 뒤 `scripts/archive_photos.json`에 해당 No의 `photos[].src`/`alt`를 추가하고, 소개문·작가 노트가 있으면 `scripts/archive_texts.json`에 `{label, text}`로 추가(원문 그대로, 요약·수정 금지)한다. 단, 줄바꿈은 인스타그램과 같을 필요 없음 — 문장 중간의 줄바꿈은 잇고 내용에 맞춰 문단(`\n\n`)으로 나누되, 제목·목록·크레딧·시는 줄바꿈 유지(2026-12-26 운영자 결정). 이후 `python3 scripts/build-archive.py` 실행 한 번으로 `archive/{No}.html` 재생성(1번 사진이 자동으로 대표 이미지·og:image, 나머지는 하단 갤러리, 소개문/작가노트는 요약 아래 섹션으로) **+ `archive.html` 목록(관·유형·작가 포함, 작가 많으면 "외 N명"으로 축약) + hall1.html/hall2.html의 "이 공간에서 열린 최근 전시" 섹션까지 전부 자동 갱신**(제목에 "(예정)"이 붙은 미개최 전시는 최근 전시에서 제외). 아직 시작하지 않은 전시는 제목 끝에 " (예정)"을 붙여 등록하면 시작일 0시에 자동으로 제거된다(손으로 지울 필요 없음). `sitemap.xml`만 여전히 수동 갱신 — 항목을 추가할 때 직접 반영할 것.

**이미지 처리 방식**: `images/` 폴더의 실제 파일을 `<img src="images/image_XX.ext">`로 참조 (2026-12-19부터 — 이전엔 Base64로 HTML에 직접 임베드했으나 페이지 용량이 과도하게 커지는 문제(index.html 1.9MB 등)로 분리함). 새 이미지 추가 시 `images/`에 파일로 저장 후 상대 경로로 참조할 것 — Base64 재임베드 금지.

## vercel.json 라우팅
```json
{
  "cleanUrls": true,
  "trailingSlash": false,
  "redirects": [
    {"source": "/", "has": [{"type": "host", "value": "depthend-gallery.vercel.app"}],
     "destination": "https://www.depthend-gallery.com/", "permanent": true},
    {"source": "/:path*", "has": [{"type": "host", "value": "depthend-gallery.vercel.app"}],
     "destination": "https://www.depthend-gallery.com/:path*", "permanent": true},
    {"source": "/about", "destination": "/#rooms", "permanent": true}
  ],
  "rewrites": [
    {"source": "/hall1", "destination": "/hall1.html"},
    {"source": "/hall2", "destination": "/hall2.html"},
    {"source": "/location", "destination": "/location.html"},
    {"source": "/archive", "destination": "/archive.html"},
    {"source": "/faq", "destination": "/faq.html"},
    {"source": "/archive/:no", "destination": "/archive/:no.html"}
  ]
}
```
`/:path*` 규칙만으로는 메인(`/`)이 리다이렉트되지 않아(2026-12-31 확인) `/` 규칙을 따로 둠 — 지우지 말 것.

⚠️ **routes(레거시)와 cleanUrls를 함께 쓰면 충돌**한다. `redirects`/`rewrites`는 `cleanUrls`와 공존 가능하므로 반드시 이 세 가지만 사용할 것(`routes` 금지).

## 페이지별 상세

### index.html - 메인 페이지
- 히어로 슬라이더 (`sliderTrack`), 4초 자동 전환
- 1관/2관 카드 + 자세히 보기 버튼 (`href="/hall1"`, `/hall2"` — 절대 경로, 앵커(`#`) 아님)
- "두 개의 공간"(`#rooms`) 섹션 하단에 Partners(함께한 학교·단체)·Programs(작가 지원 프로그램) 블록 — 2026-12-20 삭제된 `/about` 페이지 내용 중 일부를 이관
- 인스타그램 섹션
- JS: main slider(`sliderTrack`) + reveal observer
- FAQPage JSON-LD 없음(전체 FAQ는 `/faq`에만 — 중복 방지)

### hall1.html - 뎁센드 1관
- 슬라이더 (`h1Track`), 7장 (7번째 슬라이드는 도면 이미지 `images/depthend1_floorplan.png`)
- 섹션 순서: INTRO → 내부 영상 → CHECK POINT → 도면 → 전시 사진 → 대관료 → 이용 시간 → 대관 절차(6단계) → 발급 서류 → 시설 → 이용 안내 → FAQ(1관 관련 13문항) → 이 공간에서 열린 최근 전시
- **내부 영상**(`#hallVideo`, 2027-01-01): `videos/hall1-tour.mp4`(세로 720×1280, 43초, 소리 제거, 7.6MB) + `images/hall1-tour-poster.jpg`. 화면에 들어오면 무음 자동 재생·벗어나면 일시정지, `preload="none"`이라 보기 전엔 내려받지 않음. 모바일은 좌우 여백 없이 꽉 차게, PC는 최대 폭 420px 가운데 정렬
- **전시 사진**(`#exTrack`, 2027-01-01): `images/hall1-exhibitions/01~26.jpg`(긴 변 1400px, 위치정보 등 촬영 정보 제거). 사진을 자르지 않고 원본 비율로 표시 — PC는 높이 520px로 나란히, 모바일은 한 장씩 좌우 여백 없이. 화면에 보일 때만 4.5초마다 자동 넘김. 사진을 추가할 때는 `.ex-slide` 한 줄만 추가하면 됨(장수는 자동 계산)
- Room 1·2·3 세 공간 구성 (바닥 재질 설명/"연결 공간"/"무인 운영" 표현 사용 금지)
- JS: **h1 슬라이더만 포함** (`sliderTrack` 참조 없음 — index용 JS와 절대 공유 금지)
- `<style>`에 `.reveal { opacity: 1; transform: none; }` 오버라이드 포함 (스크롤 트리거 없이 즉시 표시)
- FAQPage JSON-LD = 화면에 보이는 FAQ 섹션과 100% 동일한 13문항만 (전체 25문항 아님)
- **"이 공간에서 열린 최근 전시"**(2026-12-20 추가): 1관 최근 6건을 대표 사진·전시명·기간과 함께 카드로 표시, `/archive/{No}`로 링크. `<!-- RECENT_EXHIBITIONS_START/END -->` 마커 사이를 `scripts/build-archive.py` 실행 시 자동 갱신 — **손으로 수정 금지**(다음 빌드 때 덮어써짐). "(예정)" 표시가 붙은 미개최 전시는 제외하고 선정

### hall2.html - 뎁센드 2관
- 슬라이더 (`h2Track`), 13장 (5번째 슬라이드는 도면 이미지 `images/depthend2_floorplan.png`)
- **내부 영상**(`#hallVideo`, 2027-01-01): `videos/hall2-tour.mp4`(가로 1280×720, 56초, 소리 제거) + `images/hall2-tour-poster.jpg`. CHECK POINT 위, 동작은 1관과 동일. PC는 최대 폭 900px 가운데 정렬
- **전시 사진**(`#exTrack`, 2027-01-01): `images/hall2-exhibitions/01~28.jpg`. 대관료 위, 모양·동작은 1관과 동일
- hall1.html과 동일한 섹션 순서(이 공간에서 열린 최근 전시 포함), FAQ는 2관 관련 14문항
- JS: **h2 슬라이더만 포함** (`sliderTrack` 참조 없음)
- 동일하게 `.reveal` 오버라이드 포함

### location.html - 오시는 길
- 1관/2관 주소 + 네이버 지도 링크, 지하철 정보
- JS: common only
- FAQPage JSON-LD 없음

### archive.html - 전시 아카이브 목록
- 183건 전체를 최신순 텍스트 목록으로 표시 (관/유형/연도 클라이언트 사이드 필터, 크롤러는 필터 없이 전체 텍스트 읽음)
- 각 행: 기간 + 전시명(《》 등 데이터 그대로) + 작가(4명 이하면 전부, 초과하면 앞 3명 + "외 N명" — `build-archive.py`의 `truncate_artist_for_listing()`) + 관·유형. 작가가 "—"(미기재)인 행은 작가 줄 생략
- 각 행 → `/archive/{No}` 상세 페이지로 링크
- 인스타그램 embed.js 사용 안 함 (아카이브 전체에서 미사용 — 사진이 직접 반영된 뒤로 상세 페이지의 임베드도 제거됨)

### archive/{No}.html - 전시 상세 페이지 (183개)
- `scripts/build-archive.py`로 생성 (소스: `scripts/archive-data.json` + `scripts/archive_photos.json` + `scripts/archive_texts.json`)
- 제목: `No.{No} {전시명} | {기간} | 성수 뎁센드 갤러리 {관}`, H1 = 전시명 (전시명은 데이터 그대로, 코드에서 괄호를 더 붙이지 않음)
- 정보표(기간/장소/작가·단체/유형 — 작가 칸은 몇 명이든 전부 표시, 줄바꿈은 기본 wrap에 맡김) + 대표 사진(1번, 장식 선 없음 — 2026-12-31 운영자 결정) + 요약(desc) + 전시 소개·작가 노트(`archive_texts.json`에 있는 167건만, H2 제목 + 문단 `<p>`/문단 내 줄바꿈 `<br>`, 원문 그대로 — 없는 19건은 요약만) + 사진 갤러리(2번 이후, 3열 그리드) + 인스타그램 원문 링크 + 해당 관 대관 안내 링크 (인스타그램 블록쿼트 임베드는 사진 반영 후 제거)
- 메타 설명·JSON-LD description은 항상 짧은 desc 기반 — 전시 소개·작가 노트 원문은 절대 넣지 않음
- ExhibitionEvent JSON-LD (날짜는 자료에서 확인 가능한 정밀도까지만 파싱 — 불확실한 날짜를 지어내지 않음)
- 사진: 973장 반영 완료(No당 최대 8장, No.133은 릴스뿐이라 사진 없음 — 텍스트+인스타 링크만). 대표 사진(1번)이 og:image/twitter:image로도 쓰임, 사진 없는 항목은 공통 og:image로 폴백. 모든 `<img>`에 width/height 지정, 대표 사진 제외 `loading="lazy"`
- 대표 사진(1번, 보통 포스터)이 실제 가로<세로(세로형)면 `.archive-feature-img`에 `portrait` 클래스 추가 → 최대 폭 420px로 표시. 모든 대표 사진은 자르지 않고 원본 비율 그대로 전체 표시(2026-12-31) (build-archive.py가 width/height로 자동 판별, 손으로 지정하지 않음)
- nav 로고 이미지는 `/images/...` 루트 상대경로 사용 (한 단계 하위 디렉터리라 `images/...`로 쓰면 깨짐)

### faq.html - 자주 묻는 질문
- 25문항 전체를 화면에 노출(예약·결제/서류/이용 시간·운영/공간·설치/위치·주차/홍보·용도 6개 섹션) + 동일한 FAQPage JSON-LD
- hall1/hall2의 FAQ 서브셋과 반드시 원문 일치 (문구 변경 시 양쪽 다 수정)

## 대관료 (최신: 2026-09-20 기준)

### 1관 (11평)
| 기간 | 요금 |
|---|---|
| 5일 이상 | 8만원 / 1일 |
| 4일 | 9만원 / 1일 |
| 3일 | 11만원 / 1일 |
| 1~2일 | 13만원 / 1일 |

주말 포함 대관 시 최소 4일부터 가능.

### 2관 (32평)
| 기간 | 요금 |
|---|---|
| 5일 이상 | 16만원 / 1일 |
| 4일 | 19만원 / 1일 |
| 3일 | 22만원 / 1일 |
| 2일 | 25만원 / 1일 |
| 1일 | 30만원 / 1일 |

대관 절차: 상담·현장 답사 → 계약서 작성 → **보증금과 대관료 납부**(납부 선착순으로 일정 확정) → 입실 전날 비밀번호 안내 → 셀프 설치·운영·철수. 첫날 오전 8시 입실, 마지막날 오후 8시까지.

⚠️ **가격은 다음 곳에 흩어져 있으므로 변경 시 전부 함께 수정할 것**:
- `hall1.html` / `hall2.html`의 `.pricing-table` 본문
- `faq.html`의 "대관료는 얼마인가요?" 문항 (화면 + JSON-LD) — hall1.html/hall2.html에도 동일 문항이 FAQ 서브셋으로 포함되어 있으면 함께 수정
- `hall2.html`의 `<meta name="description">` (2관 가격 언급)

## SEO 설정
- 타겟 키워드: 갤러리 대관, 갤러리 대여, 서울 갤러리 대관, 졸업전시 대관
- 각 페이지: 고유 title/description/canonical, Open Graph(og:image 포함), JSON-LD(LocalBusiness + WebSite 공통, FAQPage는 `/faq`·`hall1`·`hall2`에만)
- **FAQPage 중복 금지**: 화면에 보이는 FAQ가 없는 페이지(index/location/archive)에는 FAQPage JSON-LD를 넣지 않는다. 화면 텍스트와 JSON-LD 텍스트는 항상 100% 일치해야 함
- Google Search Console / Naver Search Advisor 등록 완료, sitemap.xml 제출 완료 (189개 URL)

## 디자인 스펙
- 폰트: Pretendard (jsDelivr 가변 글꼴, 2026-12-31 Noto Sans KR에서 변경). 굵기는 본문·메뉴 400 / 강조·라벨·FAQ 질문 600 / 제목 800 — 300·500은 쓰지 않음(카카오 버튼 글자만 700)
- 배경/헤더: 흰색
- 이미지 비율: 4:3 (PC/모바일 동일)
- 로고: 헤더에만 (푸터 로고 없음)
- 모바일: 로고 상단 + 메뉴 하단 배치, vertical divider 비표시
- 네비게이션: 갤러리 소개 / 뎁센드 갤러리 1관 / 뎁센드 갤러리 2관 / 오시는 길 / 전시 아카이브 / FAQ (6개, 전 페이지 공통 — 새 페이지 추가 시 전부 갱신). "갤러리 실적"은 2026-12-20 삭제
- 카카오톡 플로팅 버튼(`.kakao-float`, 2026-12-31): 전 페이지 우측 하단 원형, 말풍선(TALK 글자 없음) 아래 "문의" 글자, 오픈채팅 링크. 최상위 6개 HTML의 `<style>` 끝과 푸터 바로 뒤에 동일하게 있고, archive/{No}.html은 archive.html에서 자동으로 가져감. 푸터 글자가 가려지지 않게 좌우 여백을 조정해 둠
- 방문자 통계(2026-12-31): Vercel Web Analytics(무료, 월 5만 건·30일 기록). 최상위 6개 HTML의 `</body>` 바로 앞 `<!-- ANALYTICS -->` 코드, archive/{No}.html은 archive.html에서 자동으로 가져감. 새 최상위 페이지를 만들면 똑같이 넣을 것
- **글자 크기 체계** (2026-12-31, 운영자가 duedance.com 매거진 본문과 비슷하게 맞추기로 결정 — "B안"):
  - 메뉴(`.nav-links a`): 0.8125rem(13px) — 데스크톱·모바일 동일(기존엔 모바일만 0.65rem으로 더 작았음)
  - 본문(문단/목록/표/FAQ 등 읽는 글 전부): 1rem(16px), 줄 간격 1.7, 색 `var(--charcoal)`. 0.9375rem은 더 이상 쓰지 않음
  - 예외: FAQ 답변("A. …")은 질문보다 연하게 `var(--mid)` 유지 — faq/hall1/hall2 동일. hall1/hall2 "이런 점이 좋아요"의 항목 설명(굵은 글자 뒤 — 이하)도 `var(--mid)`
  - `body`에 `word-break: keep-all; overflow-wrap: break-word` — 단어 중간에서 줄이 끊기지 않게 함
  - 라벨/태그/버튼/각주/CTA 링크(0.6~0.78rem대)는 변경 없음(의도적으로 작게 유지)
  - archive/{No}.html은 `scripts/build-archive.py`에 동일하게 반영되어 재생성 시 자동 적용

## 슬라이더 CSS 핵심 규칙
맨 위 슬라이드 3개(index `sliderTrack` / hall1 `h1Track` / hall2 `h2Track`)는 2027-01-01부터 `transform` 이동이 아니라 가로 스크롤 + `scroll-snap`으로 넘어감(손가락·트랙패드로 밀기 가능, 화살표·점·자동 넘김 유지). `transform`/`transition`을 다시 넣지 말 것
```css
/* 슬라이드 크기 고정 - 모바일 이미지 확대/오버플로우 방지 */
.slide, .h1-slide, .h2-slide {
  min-width: 0; width: 100%; height: 100%;
  flex: 0 0 100%; overflow: hidden;
}
/* 서브 페이지 콘텐츠 즉시 표시 (IntersectionObserver 없이) */
.reveal { opacity: 1; transform: none; }
```

## 작업 시 반드시 지킬 것
1. **슬라이더 JS 절대 공유 금지** — index의 main slider JS를 hall 페이지에 넣으면 `sliderTrack` 미존재로 전체 JS 크래시
2. **서브 페이지 `.reveal` 오버라이드 필수** — 없으면 흰 화면 버그 재발
3. **vercel.json은 `routes` 금지** — `redirects`/`rewrites`/`cleanUrls`만 사용
4. **가격/연락처 등 반복 정보 수정 시 관련 파일 전부 확인** (위 "대관료" 섹션 참고)
5. **FAQ 문구 수정 시 화면 텍스트와 JSON-LD를 항상 같이 수정** — `faq.html`(전체 25문항)과 `hall1.html`/`hall2.html`(서브셋)에 같은 문항이 있으면 전부 동일하게
6. **아카이브 추가/수정은 `scripts/archive-data.json`(+ 사진/소개문 있으면 `archive_photos.json`/`archive_texts.json`) → `python3 scripts/build-archive.py` 순서로** — `archive/{No}.html`과 `archive.html`의 `<!-- ARCHIVE_ROWS_START/END -->` 사이를 직접 손으로 고치지 말 것(다음 빌드 때 덮어써짐). `sitemap.xml`만 추가 시 직접 갱신
7. **archive/ 하위 페이지의 로고 등 공유 이미지는 `/images/...` 루트 상대경로 사용** — 다른 최상위 페이지의 `images/...` 상대경로를 그대로 복사하면 깨짐
8. **문안 임의 변경 금지** — hall1/hall2/FAQ 문구는 운영자가 확정한 내용(`docs/site-upgrade/` 기반, 현재는 삭제됨)이므로 바닥 재질 설명, "연결 공간", "무인 운영" 등 금지 표현을 다시 쓰지 말고, 사실 확인 없이 새 정책(환불 규정, 할인 등)을 지어내지 말 것
9. **hall1.html/hall2.html의 "이 공간에서 열린 최근 전시" 섹션은 `<!-- RECENT_EXHIBITIONS_START/END -->` 마커 사이를 손으로 고치지 말 것** — `python3 scripts/build-archive.py` 실행 시 자동 갱신되며 수동 수정은 다음 빌드 때 덮어써짐
10. **새 페이지·주소 추가/삭제 시 `og:url`이 `canonical`과 항상 일치하는지 확인** — 2026-12-20에 hall1/hall2/location/archive/faq 5개 페이지의 og:url이 전부 메인 주소로 잘못 고정돼 있던 걸 발견해 수정함(복붙 실수로 재발하기 쉬움)

## 알려진 이력 (요약)
- 서브 페이지 흰 화면 → `.reveal` opacity 오버라이드로 해결
- 1관/2관 슬라이더 버튼 미작동 → 페이지별 JS 완전 분리로 해결
- 모바일 이미지 확대/겹침 → `flex: 0 0 100%` + 컨테이너 `overflow: hidden`으로 해결
- robots.txt 네이버 미인식 → `User-agent: Yeti` 블록 추가로 해결
- "자세히 보기" 링크 미작동 → 앵커(`#hall1`) → 절대 경로(`/hall1`)로 수정
- 2026-09-20: 2관 대관료 인하 (18/22/26 → 16/19/22/25만원, 1일은 30만원 유지)
- 2026-12-19: 커스텀 도메인 `depthend-gallery.com` 구매(Vercel 레지스트라, $11.90/년, 자동갱신 ON) + 프로젝트 연결 완료. 전 페이지 canonical/OG/JSON-LD, sitemap.xml, robots.txt를 `depthend-gallery.vercel.app` → `www.depthend-gallery.com`으로 전면 교체

## 관련 프로젝트 / 네이버 SEO 메모 (2026-11-02)
- **blog-rank** (moiraillo/blog-rank, https://blog-rank-five.vercel.app/): 키워드별 네이버 UGC 영역(urB_coR, 없으면 urB_boR) 순위와 그 안의 내 블로그 순위 확인 툴. 이 저장소와 섞지 않기 위해 별도 저장소로 분리함 — 툴 관련 작업은 그쪽에서
- '갤러리 대관' 네이버 통합검색(PC): 파워링크·쇼핑 → … → urB_coR(블로그·카페 글) 6위 → 플레이스 7위. 웹사이트 자체가 노출될 자리는 거의 없음
- 노출 전략: 네이버 스마트플레이스 관리 + 뎁센드 네이버 블로그 운영 (제목에 "성수 갤러리 대관" 등, 본문 끝 대관 안내·연락처·해시태그 고정, 전시마다 소개 글로 최신성 유지)

## TODO
- 네이버 블로그 개설 여부 미결정 (개설 시 blog-rank에 블로그 ID 등록해서 추적)
- Google/Naver 색인 완료까지 2~4주 소요 예정 (아카이브 183개 페이지 추가분도 재색인 필요)
- **[데이터 대기] Review/AggregateRating 구조화 데이터** — 실제 리뷰가 쌓이기 전까지는 추가 불가 (가짜 평점 금지). 네이버 플레이스/구글에 리뷰 축적되면 추가
- 외부 마켓플레이스(스페이스클라우드 등) 등록 검토 — 경쟁사(레온갤러리) 대비 교차 노출 채널 부재
- llms.txt 도입 검토 (AI 크롤러 대상 robots.txt 격 신생 표준)
- 용도별 페이지(예: "졸업전시·단체전 대관") 신설 검토 — 아카이브가 쌓였으니 운영자가 다음 단계로 요청할 예정

## 완료된 작업 (2026-12-21)
- 아카이브 전시 소개문·작가 노트 162건 반영 — `content/archive-texts` 브랜치(운영자가 인스타그램 본문에서 발췌)를 `scripts/archive_texts.json`(신규)으로 받아, 상세 페이지 요약 아래 H2 섹션(전시 소개 / 작가 노트)으로 추가. 원문 그대로(요약·수정 없음), 문단은 `<p>`, 시처럼 줄바꿈이 중요한 글은 문단 내 `<br>`로 유지. 자료 없는 21건은 기존 요약만 유지. 메타 설명·JSON-LD description에는 원문을 넣지 않고 기존 짧은 desc만 사용
- 전시명 표기 《》로 사이트 전체 통일(125건) — `archive-data.json`/`archive_photos.json` alt 텍스트 갱신분을 반영. 제목·H1·title·og:title·archive.html 목록·hall1/hall2 "최근 전시" 섹션 전부 데이터에서 그대로 가져오므로 코드 변경 없이 자동 반영(코드에서 괄호를 별도로 붙이는 곳 없음을 확인)
- `archive.html`의 183개 행을 하드코딩 HTML에서 `build-archive.py` 자동 생성으로 전환(`<!-- ARCHIVE_ROWS_START/END -->` 마커) — 데이터 변경 시 수동 동기화 누락 위험 제거. 각 행에 작가 정보 추가(4명 이하 전부, 초과 시 앞 3명 + "외 N명"), 상세 페이지 정보표는 인원 제한 없이 전체 표시
- 작가 칸 13건을 인원수 표기("8인", "20여 명" 등)에서 실제 참여 작가 이름으로 교체(`content/archive-texts` 두 번째 커밋) 반영, 최대 19명(No.177)까지 상세 페이지 정보표에서 자연스럽게 줄바꿈되는 것 확인
- CLAUDE.md에 archive_texts.json/아카이브 자동 생성 범위 확장 반영

## 완료된 작업 (2026-12-20)
- `.vercelignore` 추가(CLAUDE.md, scripts/ 배포 제외 — 그동안 공개 URL로 노출되고 있었음)
- hall1/hall2/location/archive/faq 5개 페이지의 og:url이 메인 주소로 잘못 고정돼 있던 것을 각 페이지 canonical과 일치하도록 수정
- hall1.html/hall2.html에 "이 공간에서 열린 최근 전시" 섹션 신설 — 해당 관의 최근 개최 전시 6건(미개최 "(예정)" 제외)을 대표 사진·전시명·기간과 함께 카드로 표시, `/archive/{No}` 링크. `scripts/build-archive.py`가 아카이브 페이지 생성과 함께 이 섹션도 자동 갱신
- 전 페이지 푸터 저작권 연도 ©2025 → ©2026 갱신 (archive 183개 페이지 포함)
- 구조 변경(`/about` 삭제 등)에 따른 SEO 후속 조치: `/about` → `/#rooms`(Partners·Programs가 이사한 위치) 301 리다이렉트 추가(죽은 링크·404 방지), sitemap.xml 전체 189개 URL의 lastmod를 2026-12-20으로 갱신(오늘 실제로 전부 변경됐으므로). Google Search Console/Naver Search Advisor에 sitemap 재제출 + `/about` URL 제거 요청 + index.html 재색인 요청은 운영자가 직접 콘솔에서 처리 필요(API 접근 불가)
- 메뉴·본문 글자 크기 확대 ("옵션 A") — 운영자에게 현재/A/B/C 4가지 크기 비교 이미지(PC·모바일)를 보여주고 A안으로 결정. 메뉴 0.8125rem(13px, 모바일도 동일하게 통일), 본문 1단계 0.9375rem(15px), 본문 2단계(강조) 1rem(16px)로 전 페이지 통일. 라벨/버튼/각주는 변경 없음. archive 183개 페이지는 build-archive.py 재실행으로 자동 반영
- `/about` 페이지("숫자로 보는 뎁센드") 전체 삭제, 네비게이션에서 "갤러리 실적" 제거(7개→6개). 통계(연도/관/유형별)는 삭제, Partners(함께한 학교·단체)·Programs(작가 지원 프로그램) 블록만 index.html "두 개의 공간" 섹션 하단으로 이관. 작가 지원 프로그램은 운영자 요청으로 "전시 공모"·"디퓨저 패키지 제작" 2개 항목 제외하고 "그룹전 멤버 매칭"(신청 구글폼 링크 추가)·"인스타그램 홍보" 2개만 유지. vercel.json/sitemap.xml에서 /about 라우팅·URL 제거
- 아카이브 상세 페이지 인스타그램 임베드(blockquote + embed.js) 제거 — 사진이 직접 반영돼 임베드가 중복/불필요해짐. "인스타그램에서 원문 보기" 링크는 유지
- 아카이브 상세 페이지 사진 973장 반영 — 운영자가 로컬 세션에서 인스타그램 내보내기 사진을 전시별(최대 8장)로 정리해 `content/site-upgrade` 브랜치에 업로드, 긴 변 1000px/JPEG로 웹 최적화된 상태로 전달받음. `images/archive/{No}/{n}.jpg` + `scripts/archive_photos.json`으로 영구 반영하고 `build-archive.py`에 대표 이미지(og:image 겸용)·3열 갤러리 그리드·width/height·loading="lazy" 로직 추가, 183개 페이지 재생성. No.133(릴스만 있는 공연)은 명세대로 사진 없이 텍스트+인스타 링크만 유지

## 완료된 작업 (2026-12-19)
- SEO/GEO 감사 후 개선 작업 1단계: Base64 인라인 이미지 → `images/` 폴더 실제 파일 참조로 전환 (index.html 1.9MB→32KB 등 전체 페이지 대폭 경량화, Core Web Vitals/크롤러 접근성 개선)
- 커스텀 도메인 `depthend-gallery.com` 구매·연결, 전 페이지 SEO URL `www.depthend-gallery.com`으로 교체
- Google Search Console 도메인 속성 등록 + 소유권 확인(DNS TXT) 완료
- Naver Search Advisor 사이트 등록 + 소유권 확인(HTML 태그) + sitemap.xml 제출 완료
- 네이버 웹페이지 수집 요청: index/hall1/hall2/location/archive 5개 URL 전부 제출
- `depthend-gallery.vercel.app` → `www.depthend-gallery.com` 301 리다이렉트 적용 (vercel.json, 기존 유입/인용 신호 보존)
- og:image/twitter:image 전 페이지 추가 (SNS·AI 검색 이미지 카드 노출)
- alt 텍스트 전면 개선 (중복 제거, 키워드 포함), sitemap lastmod 추가, target="_blank" rel="noopener noreferrer" 추가
- FAQPage 구조화 데이터 4→7개 확장 (대관 절차/장비 대여/전시 외 용도) → 이후 아래 site-upgrade 작업으로 25문항 체계로 재구성됨
- LocalBusiness sameAs에 네이버 플레이스(1관/2관) 링크 추가
- **site-upgrade 콘텐츠 반영** (운영자 확정 문안, `content/site-upgrade` 브랜치 자료 기반):
  - 도보시간 7분/11평 통일, og 페이지별 차별화, H1 정리(페이지당 1개)
  - hall1/hall2 페이지 전면 확장 (INTRO/CHECK POINT/도면/이용시간/대관절차/발급서류/시설/이용안내), 새 도면 이미지 적용, Room1·2·3 표기 통일
  - `/faq.html` 신설 — 25문항 전체 + FAQPage JSON-LD, hall1/hall2는 관련 서브셋만 화면+JSON-LD 노출, index/location/archive는 FAQPage 제거(중복 해소)
  - 전시 아카이브 183건을 `/archive/{No}` 개별 페이지로 전환 (`scripts/archive-data.json` + `scripts/build-archive.py`), `archive.html` 목록은 텍스트 목록+필터로 개편
  - `/about.html` 신설 — 누적 전시 183건 통계(연도/관/유형별), 함께한 학교·단체, 작가 지원 프로그램
  - 네비게이션에 FAQ·갤러리 실적 추가 (총 7개 링크)
