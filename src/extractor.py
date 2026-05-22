import json
import time
import os
from pathlib import Path
from google import genai
from google.genai import errors as genai_errors
from google.genai import types

BATCH_SIZE = 150

ABBREVS = {
    # 구약 (39권)
    "gn", "ex", "lv", "nm", "dt",
    "js", "jud", "rt", "1sm", "2sm", "1kgs", "2kgs", "1ch", "2ch", "ezr", "ne", "et",
    "job", "ps", "prv", "ec", "so",
    "is", "jr", "lm", "ez", "dn",
    "ho", "jl", "am", "ob", "jn", "mi", "na", "hk", "zp", "hg", "zc", "ml",
    # 신약 (27권)
    "mt", "mk", "lk", "jo", "act", "rm", "1co", "2co", "gl", "eph",
    "ph", "cl", "1ts", "2ts", "1tm", "2tm", "tt", "phm", "hb", "jm",
    "1pe", "2pe", "1jo", "2jo", "3jo", "jd", "re",
}

_client = None

def _get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    return _client


def _build_prompt(verses: list) -> str:
    lines = "\n".join(f'{v["id"]}: {v["content"]}' for v in verses)
    return f"""다음 개역한글 성경 구절들에서 각 절의 핵심 의미를 담은 단어들을 해시태그로 추출하세요.

규칙:
- 조사, 어미, 접속사 등 문법적 요소는 제외
- 명사, 동사(기본형), 형용사(기본형) 중 의미있는 것만 추출
- 동사/형용사는 기본형으로 변환 (예: "창조하시니라" -> "#창조", "좋았더라" -> "#좋다")
- 절당 3~7개 태그 추출

반드시 아래 JSON 형식으로만 응답하세요. 다른 텍스트 없이 JSON만:
{{
  "verse_id": ["#태그1", "#태그2"],
  ...
}}

구절 목록:
{lines}"""


def _parse_response(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text.strip())


def _apply_tags(verses: list, tag_map: dict) -> list:
    return [{**v, "tags": tag_map.get(v["id"], v["tags"])} for v in verses]


def tag_book(book: dict, output_dir: str, delay: float = 6.1) -> tuple[dict, bool]:
    """
    Returns (updated_book, completed).
    completed=False means quota was hit mid-way — partial progress is saved.
    """
    if book["abbrev_en"] not in ABBREVS:
        return book, True

    client = _get_client()
    verses = book["verses"]
    batches = [verses[i:i + BATCH_SIZE] for i in range(0, len(verses), BATCH_SIZE)]
    total = len(batches)

    # Pre-mark verses with no biblical content so they don't block completion
    tag_map = {v["id"]: ["#없음"] for v in verses if not v["tags"] and v["content"].replace(" ", "").strip() == "(없음)"}

    for idx, batch in enumerate(batches, 1):
        if all(v["tags"] or v["id"] in tag_map for v in batch):
            continue

        api_verses = [v for v in batch if not v["tags"] and v["id"] not in tag_map]
        first_ref = api_verses[0]["ref"]
        last_ref = api_verses[-1]["ref"]
        print(f"  배치 {idx}/{total} ({first_ref}~{last_ref}, {len(api_verses)}절)", end=" ", flush=True)
        prompt = _build_prompt(api_verses)

        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config={"max_output_tokens": 65536},
            )
            result = _parse_response(response.text)
            tag_map.update(result)
            print(f"OK ({len(result)}절)")
        except genai_errors.ClientError as e:
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                print(f"QUOTA 한도 초과 - 여기까지 저장 후 중단")
                updated = {**book, "verses": _apply_tags(verses, tag_map)}
                _save(updated, output_dir)
                return updated, False
            print(f"FAIL API 오류: {e}")
        except Exception as e:
            print(f"FAIL 파싱 실패: {e}")

        time.sleep(delay)

    updated = {**book, "verses": _apply_tags(verses, tag_map)}
    return updated, True


def _save(book: dict, output_dir: str):
    path = Path(output_dir) / f"{book['book']}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(book, f, ensure_ascii=False, indent=2)


def tag_books_combined(books: list[dict], output_dir: str, delay: float = 6.1) -> tuple[list[dict], bool]:
    """
    여러 소형 책을 API 1회 호출로 묶어 태깅한다.
    Returns (updated_books, completed).
    """
    tag_map = {
        v["id"]: ["#없음"]
        for book in books
        for v in book["verses"]
        if not v["tags"] and v["content"].replace(" ", "").strip() == "(없음)"
    }

    api_verses = [
        v for book in books for v in book["verses"]
        if not v["tags"] and v["id"] not in tag_map
    ]

    if api_verses:
        print(f"  API 요청 {len(api_verses)}절", end=" ", flush=True)
        try:
            response = _get_client().models.generate_content(
                model="gemini-2.5-flash",
                contents=_build_prompt(api_verses),
                config={"max_output_tokens": 65536},
            )
            result = _parse_response(response.text)
            tag_map.update(result)
            print(f"OK ({len(result)}절)")
        except genai_errors.ClientError as e:
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                print("QUOTA 한도 초과 - 저장 후 중단")
                updated = [{**b, "verses": _apply_tags(b["verses"], tag_map)} for b in books]
                for b in updated:
                    _save(b, output_dir)
                return updated, False
            print(f"FAIL API 오류: {e}")
            return books, True
        except Exception as e:
            print(f"FAIL 파싱 실패: {e}")
            return books, True
        time.sleep(delay)

    updated = [{**b, "verses": _apply_tags(b["verses"], tag_map)} for b in books]
    for b in updated:
        _save(b, output_dir)
    return updated, True
