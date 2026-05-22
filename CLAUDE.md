# bibleDB

개역한글 성경 66권을 절 단위 JSON DB로 변환하고, 각 절에 등장하는 어휘를 키워드 태그로 저장하여 신학적 개념 간 연결망을 분석하는 프로젝트.

## 현재 상태

- 신약 27권 태그 완료 (7,920절, 누락 10절)
- 구약 39권 파싱 완료, 태그 미완
- 태그 정규화 완료 (고유 태그 5,133 → 4,838개)
- 시각화(`NetworkAnalysis/`) 재작업 예정

## 디렉토리 구조

```
bibleDB/
├── data/
│   ├── ko_ko.json               # 원본 성경 데이터 (입력, 수정 금지)
│   ├── books/                   # 66권 개별 JSON (파이프라인 출력)
│   └── tags/
│       ├── frequency.json       # 태그 빈도 (3_count_tags 출력)
│       ├── clusters_draft.json  # 정규화 후보 초안 (4_detect_variants 출력)
│       └── frequency_normalized.json  # 정규화 후 빈도 (5_merge_variants 출력)
├── pipeline/                    # 순서대로 실행하는 스크립트
│   ├── parse_books.py           # 1단계
│   ├── tag_books.py             # 2단계
│   ├── count_tags.py            # 3단계
│   ├── detect_variants.py       # 4단계
│   └── merge_variants.py        # 5단계
├── src/                         # 파이프라인이 공유하는 모듈
│   ├── parser.py                # ko_ko.json 파싱 로직
│   ├── writer.py                # book JSON 파일 저장
│   └── extractor.py             # Gemini API 태깅 로직
├── tests/
│   ├── test_parser.py
│   └── test_writer.py
├── utils/
│   └── debug.py                 # 태그 공출현 조회 유틸리티
└── NetworkAnalysis/             # 시각화 (재작업 예정, 현재 미사용)
```

## 파이프라인

### 1. parse_books.py
`data/ko_ko.json` → `data/books/{책이름}.json` (66개)

```bash
python pipeline/parse_books.py
```

### 2. tag_books.py
Gemini 2.5 Flash로 신약 27권 절마다 태그 부여. `.env`의 `GEMINI_API_KEY` 필요.

```bash
python pipeline/tag_books.py          # 신약 전체 (이어서 실행 가능)
python pipeline/tag_books.py 로마서   # 특정 책만
```

- 이미 완료된 책은 자동으로 건너뜀
- 150절 미만 소형 책은 여러 권을 묶어 API 1회 호출로 처리
- 쿼터 초과(429) 시 중간 저장 후 중단 → 다음날 재실행하면 이어서 진행

### 3. count_tags.py
신약 전체 태그 빈도 집계 → `data/tags/frequency.json`

```bash
python pipeline/count_tags.py
```

### 4. detect_variants.py
동사형/명사형 중복 등 정규화 후보 탐지 → `data/tags/clusters_draft.json`

```bash
python pipeline/detect_variants.py
```

### 5. merge_variants.py
`RAW_MAP`(파일 내 하드코딩)의 alias → canonical 매핑을 전체 책에 적용.
→ `data/books/` 업데이트 + `data/tags/frequency_normalized.json`

```bash
python pipeline/merge_variants.py
```

새 정규화 규칙 추가 시: `merge_variants.py`의 `RAW_MAP` 딕셔너리를 직접 편집.

## 데이터 포맷

### `data/books/{책이름}.json`

```json
{
  "book": "요한복음",
  "abbrev_ko": "요",
  "abbrev_en": "jo",
  "verses": [
    {
      "id": "jo_1_1",
      "ref": "요1:1",
      "content": "태초에 말씀이 계시니라...",
      "tags": ["#태초", "#말씀", "#하나님"]
    }
  ]
}
```

- `id`: `{abbrev_en}_{chapter}_{verse}` 형식 (정렬·검색 키)
- `tags`: 빈 배열(`[]`)이면 미태깅 상태
- 본문에 `(없음)`이 포함된 절은 내용 없는 절로, 태그 `["#없음"]` 부여

### 태그 규칙

- `#해시태그` 형식, 절당 3~7개
- 명사·동사기본형·형용사기본형만 추출 (조사·접속사 제외)
- canonical 형태로 통일 (예: `#기도하다`가 canonical이면 `#기도`는 alias)

## src/ 모듈 요약

| 모듈 | 주요 인터페이스 |
|------|----------------|
| `parser.py` | `parse(raw_data) → list[book]` |
| `writer.py` | `write(book, output_dir) → Path` |
| `extractor.py` | `tag_book(book, output_dir)`, `tag_books_combined(books, output_dir)` |

`extractor.py`의 `BATCH_SIZE = 150` — 배치 크기 및 소형 책 판정 기준.

## 테스트

```bash
pytest
```

`parser.py`와 `writer.py`의 외부 동작(입출력)만 검증. 실제 파일시스템 사용(tmp 디렉토리).

## 주의사항

- `data/ko_ko.json`은 원본. 절대 수정하지 않는다.
- `data/books/` 파일은 파이프라인이 덮어쓴다. 수동 편집 후 파이프라인 재실행 시 유실된다.
- `tag_books.py`는 이미 완료된 절을 건너뛰므로 언제든 재실행 안전하다.
- 구약 태깅은 `extractor.py`의 `NT_ABBREVS` 집합에 구약 약어를 추가하면 활성화된다.

---

## Agent skills

### Issue tracker

Issues live as local markdown files under `.scratch/`. See `docs/agents/issue-tracker.md`.

### Triage labels

Default five-role label vocabulary (needs-triage, needs-info, ready-for-agent, ready-for-human, wontfix). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context layout — one `CONTEXT.md` + `docs/adr/` at the repo root. See `docs/agents/domain.md`.
