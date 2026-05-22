"""신약 27권 태그 전수 수집 및 빈도 집계"""
import json
from pathlib import Path
from collections import Counter

BOOKS_DIR = Path(__file__).parent.parent / "data" / "books"

NT_BOOKS = [
    "마태복음", "마가복음", "누가복음", "요한복음", "사도행전",
    "로마서", "고린도전서", "고린도후서", "갈라디아서", "에베소서",
    "빌립보서", "골로새서", "데살로니가전서", "데살로니가후서",
    "디모데전서", "디모데후서", "디도서", "빌레몬서", "히브리서",
    "야고보서", "베드로전서", "베드로후서", "요한일서", "요한이서",
    "요한삼서", "유다서", "요한계시록",
]

counter = Counter()
total_verses = 0
missing_tags = 0

for book_name in NT_BOOKS:
    path = BOOKS_DIR / f"{book_name}.json"
    if not path.exists():
        print(f"[없음] {book_name}.json")
        continue
    with open(path, encoding="utf-8") as f:
        book = json.load(f)
    for v in book["verses"]:
        total_verses += 1
        tags = v.get("tags", [])
        if not tags:
            missing_tags += 1
        for t in tags:
            counter[t.strip()] += 1

print(f"총 절수: {total_verses}")
print(f"태그 없는 절: {missing_tags}")
print(f"고유 태그 수: {len(counter)}")
print()

# 빈도순 출력
print("=== 상위 50개 태그 ===")
for tag, cnt in counter.most_common(50):
    print(f"{cnt:5d}  {tag}")

print()
print("=== 전체 태그 (빈도순) ===")
for tag, cnt in counter.most_common():
    print(f"{cnt:5d}  {tag}")

# 파일 저장
out = {
    "total_verses": total_verses,
    "missing_tags": missing_tags,
    "unique_tags": len(counter),
    "tags": {tag: cnt for tag, cnt in counter.most_common()},
}
out_path = Path(__file__).parent.parent / "data" / "tags" / "frequency.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print(f"\n저장 완료: {out_path}")
