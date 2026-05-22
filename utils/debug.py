import json
from pathlib import Path

def find_cooccurrence(tag1, tag2):
    path = Path(__file__).parent.parent / "data" / "books" / "요한복음.json"
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    matches = []
    for verse in data.get("verses", []):
        tags = verse.get("tags", [])
        if tag1 in tags and tag2 in tags:
            matches.append(f"{verse['ref']}: {verse['content']}")
            
    print(f"'{tag1}'와 '{tag2}' 동시 출현 구절 ({len(matches)}개):")
    for m in matches:
        print(f"  - {m}")

if __name__ == "__main__":
    find_cooccurrence("#예수", "#영생")
