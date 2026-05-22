import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from parser import parse
from writer import write

INPUT_FILE = Path(__file__).parent.parent / "data" / "ko_ko.json"
OUTPUT_DIR = Path(__file__).parent.parent / "data" / "books"


def main():
    print(f"읽는 중: {INPUT_FILE}")
    with open(INPUT_FILE, encoding="utf-8-sig") as f:
        raw_data = json.load(f)

    print(f"파싱 중: {len(raw_data)}권")
    books = parse(raw_data)

    print(f"저장 중: {OUTPUT_DIR}")
    for book in books:
        path = write(book, OUTPUT_DIR)
        verse_count = len(book["verses"])
        print(f"  {book['book']:12s} ({verse_count:4d}절) → {path.name}")

    total = sum(len(b["verses"]) for b in books)
    print(f"\n완료: {len(books)}권 {total:,}절")


if __name__ == "__main__":
    main()
