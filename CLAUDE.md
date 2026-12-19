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
├── hall1.html       - 뎁센드 1관 상세
├── hall2.html       - 뎁센드 2관 상세
├── location.html    - 오시는 길
├── archive.html     - 인스타그램 아카이브
├── sitemap.xml       - SEO 사이트맵
├── robots.txt        - 크롤러 설정 (Yeti 포함)
├── vercel.json        - Vercel 배포 설정 (rewrites만 사용)
└── images/            - 실제 이미지 파일 (모든 페이지에서 <img src="images/...">로 직접 참조됨)
```

**이미지 처리 방식**: `images/` 폴더의 실제 파일을 `<img src="images/image_XX.ext">`로 참조 (2026-12-19부터 — 이전엔 Base64로 HTML에 직접 임베드했으나 페이지 용량이 과도하게 커지는 문제(index.html 1.9MB 등)로 분리함). 새 이미지 추가 시 `images/`에 파일로 저장 후 상대 경로로 참조할 것 — Base64 재임베드 금지.

## vercel.json 라우팅
```json
{
  "cleanUrls": true,
  "trailingSlash": false,
  "rewrites": [
    {"source": "/hall1", "destination": "/hall1.html"},
    {"source": "/hall2", "destination": "/hall2.html"},
    {"source": "/location", "destination": "/location.html"},
    {"source": "/archive", "destination": "/archive.html"}
  ]
}
```
⚠️ **routes와 cleanUrls를 함께 쓰면 충돌**한다. 반드시 `rewrites`만 사용할 것.

## 페이지별 상세

### index.html - 메인 페이지
- 히어로 슬라이더 (`sliderTrack`), 4초 자동 전환
- 1관/2관 카드 + 자세히 보기 버튼 (`href="/hall1"`, `/hall2"` — 절대 경로, 앵커(`#`) 아님)
- 인스타그램 섹션
- JS: main slider(`sliderTrack`) + reveal observer

### hall1.html - 뎁센드 1관
- 슬라이더 (`h1Track`)
- 요금표, 대관 절차, 편의시설
- JS: **h1 슬라이더만 포함** (`sliderTrack` 참조 없음 — index용 JS와 절대 공유 금지)
- `<style>`에 `.reveal { opacity: 1; transform: none; }` 오버라이드 포함 (스크롤 트리거 없이 즉시 표시)

### hall2.html - 뎁센드 2관
- 슬라이더 (`h2Track`)
- 요금표, 대관 절차
- JS: **h2 슬라이더만 포함** (`sliderTrack` 참조 없음)
- 동일하게 `.reveal` 오버라이드 포함

### location.html - 오시는 길
- 1관/2관 주소 + 네이버 지도 링크, 지하철 정보
- JS: common only

### archive.html - 아카이브
- 인스타그램 포스트 blockquote 임베드 (instagram embed.js 포함)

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

⚠️ **가격은 다음 5개 파일에 흩어져 있으므로 변경 시 전부 함께 수정할 것**:
- `hall1.html` / `hall2.html`의 `.pricing-table` 본문
- `index.html`, `hall1.html`, `hall2.html`, `location.html`, `archive.html` 5개 파일 공통 FAQ JSON-LD (`"갤러리 대관료는 얼마인가요?"` 답변 문구)
- `hall2.html`의 `<meta name="description">` (2관 가격 언급)

## SEO 설정
- 타겟 키워드: 갤러리 대관, 갤러리 대여, 서울 갤러리 대관, 졸업전시 대관
- 각 페이지: 고유 title/description/canonical, Open Graph, JSON-LD(LocalBusiness, FAQPage, WebSite)
- Google Search Console / Naver Search Advisor 등록 완료, sitemap.xml 제출 완료

## 디자인 스펙
- 폰트: Noto Sans KR (300/400/500/700)
- 배경/헤더: 흰색
- 이미지 비율: 4:3 (PC/모바일 동일)
- 로고: 헤더에만 (푸터 로고 없음)
- 모바일: 로고 상단 + 메뉴 하단 배치, vertical divider 비표시
- 네비게이션: 뎁센드 1관 / 뎁센드 2관 / 오시는 길 / 아카이브

## 슬라이더 CSS 핵심 규칙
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
3. **vercel.json은 `rewrites`만 사용** — `routes`와 `cleanUrls` 동시 사용 금지
4. **가격/연락처 등 반복 정보 수정 시 5개 파일 전부 확인** (위 "대관료" 섹션 참고)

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
- Google/Naver 색인 완료까지 2~4주 소요 예정
- **[보류] archive.html 인스타그램 임베드 텍스트화** — 36개 전시 기록이 instagram blockquote뿐이라 크롤러/AI가 읽을 텍스트(전시명/날짜/설명)가 없음. 전시별 정보를 받아서 정적 캡션 추가 또는 인스타그램 링크 목록으로 전환 필요. 사용자가 나중에 다시 요청 예정
- **[데이터 대기] Review/AggregateRating 구조화 데이터** — 실제 리뷰가 쌓이기 전까지는 추가 불가 (가짜 평점 금지). 네이버 플레이스/구글에 리뷰 축적되면 추가
- 외부 마켓플레이스(스페이스클라우드 등) 등록 검토 — 경쟁사(레온갤러리) 대비 교차 노출 채널 부재
- llms.txt 도입 검토 (AI 크롤러 대상 robots.txt 격 신생 표준)
- 블로그/콘텐츠 허브 신설 검토 (롱테일 키워드 커버리지 확대)

## 완료된 작업 (2026-12-19)
- SEO/GEO 감사 후 개선 작업 1단계: Base64 인라인 이미지 → `images/` 폴더 실제 파일 참조로 전환 (index.html 1.9MB→32KB 등 전체 페이지 대폭 경량화, Core Web Vitals/크롤러 접근성 개선)
- 커스텀 도메인 `depthend-gallery.com` 구매·연결, 전 페이지 SEO URL `www.depthend-gallery.com`으로 교체
- Google Search Console 도메인 속성 등록 + 소유권 확인(DNS TXT) 완료
- Naver Search Advisor 사이트 등록 + 소유권 확인(HTML 태그) + sitemap.xml 제출 완료
- 네이버 웹페이지 수집 요청: index/hall1/hall2/location/archive 5개 URL 전부 제출
- `depthend-gallery.vercel.app` → `www.depthend-gallery.com` 301 리다이렉트 적용 (vercel.json, 기존 유입/인용 신호 보존)
- og:image/twitter:image 전 페이지 추가 (SNS·AI 검색 이미지 카드 노출)
- alt 텍스트 전면 개선 (중복 제거, 키워드 포함), sitemap lastmod 추가, target="_blank" rel="noopener noreferrer" 추가
- FAQPage 구조화 데이터 4→7개 확장 (대관 절차/장비 대여/전시 외 용도)
- LocalBusiness sameAs에 네이버 플레이스(1관/2관) 링크 추가
