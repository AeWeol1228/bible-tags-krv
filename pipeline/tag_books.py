import json
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from extractor import tag_book, tag_books_combined, BATCH_SIZE
from writer import write

BOOKS_DIR = Path(__file__).parent.parent / "data" / "books"

BOOK_NAMES = {
    # 구약 (39권)
    "gn": "창세기",      "ex": "출애굽기",    "lv": "레위기",
    "nm": "민수기",      "dt": "신명기",
    "js": "여호수아",    "jud": "사사기",     "rt": "룻기",
    "1sm": "사무엘상",   "2sm": "사무엘하",
    "1kgs": "열왕기상",  "2kgs": "열왕기하",
    "1ch": "역대상",     "2ch": "역대하",
    "ezr": "에스라",     "ne": "느헤미야",    "et": "에스더",
    "job": "욥기",       "ps": "시편",        "prv": "잠언",
    "ec": "전도서",      "so": "아가",
    "is": "이사야",      "jr": "예레미야",    "lm": "예레미야애가",
    "ez": "에스겔",      "dn": "다니엘",
    "ho": "호세아",      "jl": "요엘",        "am": "아모스",
    "ob": "오바댜",      "jn": "요나",        "mi": "미가",
    "na": "나훔",        "hk": "하박국",      "zp": "스바냐",
    "hg": "학개",        "zc": "스가랴",      "ml": "말라기",
    # 신약 (27권)
    "mt": "마태복음",    "mk": "마가복음",    "lk": "누가복음",
    "jo": "요한복음",    "act": "사도행전",   "rm": "로마서",
    "1co": "고린도전서", "2co": "고린도후서", "gl": "갈라디아서",
    "eph": "에베소서",   "ph": "빌립보서",    "cl": "골로새서",
    "1ts": "데살로니가전서", "2ts": "데살로니가후서",
    "1tm": "디모데전서", "2tm": "디모데후서", "tt": "디도서",
    "phm": "빌레몬서",   "hb": "히브리서",    "jm": "야고보서",
    "1pe": "베드로전서", "2pe": "베드로후서",
    "1jo": "요한일서",   "2jo": "요한이서",   "3jo": "요한삼서",
    "jd": "유다서",      "re": "요한계시록",
}


def _untagged_count(book: dict) -> int:
    return sum(
        1 for v in book["verses"]
        if not v["tags"] and v["content"].replace(" ", "").strip() != "(없음)"
    )


def _flush_small_buffer(buffer: list, output_dir: Path) -> tuple[int, bool]:
    """소형 책 버퍼를 통합 처리. Returns (tagged_count, completed)."""
    if not buffer:
        return 0, True
    names = ", ".join(b["book"] for b in buffer)
    print(f"[{names}] 통합 처리")
    updated_books, completed = tag_books_combined(buffer, str(output_dir))
    tagged = sum(sum(1 for v in b["verses"] if v["tags"]) for b in updated_books)
    total = sum(len(b["verses"]) for b in updated_books)
    status = "완료" if completed else "중단 (할당량 초과)"
    print(f"  → {tagged}/{total}절 {status}\n")
    return tagged, completed


def main():
    filter_book = sys.argv[1] if len(sys.argv) > 1 else None
    if filter_book:
        print(f"=== [{filter_book}] 태그 생성 시작 ===\n")
    else:
        print("=== 전체 태그 생성 시작 ===\n")

    total_tagged = 0
    small_buffer = []
    small_verse_count = 0

    for abbrev, book_name in BOOK_NAMES.items():
        if filter_book and book_name != filter_book:
            continue

        file_path = BOOKS_DIR / f"{book_name}.json"
        if not file_path.exists():
            print(f"[건너뜀] {book_name}.json 없음")
            continue

        with open(file_path, encoding="utf-8") as f:
            book = json.load(f)

        if all(v["tags"] or v["content"].replace(" ", "").strip() == "(없음)" for v in book["verses"]):
            total_tagged += len(book["verses"])
            print(f"[{book_name}] 이미 완료 ({len(book['verses'])}절)\n")
            continue

        untagged = _untagged_count(book)

        if untagged < BATCH_SIZE:
            # 소형 책: 버퍼에 누적
            if small_verse_count + untagged > BATCH_SIZE:
                # 버퍼가 꽉 찼으면 먼저 처리
                tagged, completed = _flush_small_buffer(small_buffer, BOOKS_DIR)
                total_tagged += tagged
                small_buffer, small_verse_count = [], 0
                if not completed:
                    print("=== 내일 다시 실행하면 이어서 진행됩니다 ===")
                    return
            small_buffer.append(book)
            small_verse_count += untagged
        else:
            # 대형 책: 버퍼 먼저 비우고 개별 처리
            if small_buffer:
                tagged, completed = _flush_small_buffer(small_buffer, BOOKS_DIR)
                total_tagged += tagged
                small_buffer, small_verse_count = [], 0
                if not completed:
                    print("=== 내일 다시 실행하면 이어서 진행됩니다 ===")
                    return

            print(f"[{book_name}]")
            updated, completed = tag_book(book, str(BOOKS_DIR))
            tagged = sum(1 for v in updated["verses"] if v["tags"])
            total_tagged += tagged
            if not completed:
                print(f"  → {tagged}/{len(updated['verses'])}절 저장 후 중단 (할당량 초과)\n")
                print("=== 내일 다시 실행하면 이어서 진행됩니다 ===")
                return
            write(updated, BOOKS_DIR)
            print(f"  → {tagged}/{len(updated['verses'])}절 완료\n")

    # 루프 종료 후 남은 소형 책 처리
    if small_buffer:
        tagged, completed = _flush_small_buffer(small_buffer, BOOKS_DIR)
        total_tagged += tagged
        if not completed:
            print("=== 내일 다시 실행하면 이어서 진행됩니다 ===")
            return

    print(f"=== 완료: 총 {total_tagged:,}절 태그 생성 ===")


if __name__ == "__main__":
    main()
