import json
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
sys.path.insert(0, str(Path(__file__).parent / "src"))

from tag_extractor import _get_client, _build_prompt, _parse_response, _apply_tags, _save

BOOKS_DIR = Path(__file__).parent / "books"
TARGETS = ["요한일서", "요한이서", "요한삼서"]


def main():
    books = []
    all_verses = []
    for name in TARGETS:
        data = json.load(open(BOOKS_DIR / f"{name}.json", encoding="utf-8"))
        books.append(data)
        all_verses.extend(data["verses"])

    print(f"총 {len(all_verses)}절 → API 1회 요청")

    client = _get_client()
    prompt = _build_prompt(all_verses)

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config={"max_output_tokens": 65536},
    )
    tag_map = _parse_response(response.text)
    print(f"응답 수신: {len(tag_map)}절 태그")

    for book in books:
        updated = {**book, "verses": _apply_tags(book["verses"], tag_map)}
        _save(updated, str(BOOKS_DIR))
        tagged = sum(1 for v in updated["verses"] if v["tags"])
        print(f"  {book['book']}: {tagged}/{len(book['verses'])}절 저장 완료")


if __name__ == "__main__":
    main()
