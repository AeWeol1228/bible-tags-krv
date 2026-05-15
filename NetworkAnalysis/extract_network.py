import json
import os
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations

BOOKS_DIR = Path(__file__).parent.parent / "books"
OUTPUT_DIR = Path(__file__).parent / "data"

def extract_network_for_book(book_file: Path):
    with open(book_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    tag_counts = Counter()
    # (tag1, tag2) -> [verse_ids]
    cooccurrence = defaultdict(list)
    verses_data = {}

    for verse in data.get("verses", []):
        tags = [t.strip() for t in verse.get("tags", []) if t.strip()]
        if not tags:
            continue
        
        verse_id = verse["id"]
        verses_data[verse_id] = {
            "ref": verse["ref"],
            "content": verse["content"],
            "tags": tags  # 태그 목록 추가
        }
        
        for tag in tags:
            tag_counts[tag] += 1
        
        # All pairs in this verse
        for t1, t2 in combinations(sorted(tags), 2):
            cooccurrence[(t1, t2)].append(verse_id)

    # Process Triads (3+ tags in one verse)
    # A link between A and B is a 'triad' link if there exists a C such that {A,B,C} are in the same verse.
    # Actually, the requirement was: "dashed if node and its neighbors are in the same verse"
    # We'll flag links that belong to a verse with 3+ tags.
    triad_links = defaultdict(set) # (t1, t2) -> set of verse_ids that have 3+ tags
    for verse in data.get("verses", []):
        tags = [t.strip() for t in verse.get("tags", []) if t.strip()]
        if len(tags) >= 3:
            verse_id = verse["id"]
            for t1, t2 in combinations(sorted(tags), 2):
                triad_links[(t1, t2)].add(verse_id)

    nodes = []
    for tag, count in tag_counts.items():
        # size_level: 1-9 -> 1, 10-99 -> 2, 100+ -> 3
        size_level = len(str(count))
        nodes.append({"id": tag, "count": count, "size_level": min(size_level, 4)})

    links = []
    for (t1, t2), v_ids in cooccurrence.items():
        links.append({
            "source": t1,
            "target": t2,
            "weight": len(v_ids),
            "verse_ids": v_ids,
            "triad_verses": list(triad_links.get((t1, t2), []))
        })

    return {
        "book": data["book"],
        "nodes": nodes,
        "links": links,
        "verses": verses_data
    }

def main():
    if not OUTPUT_DIR.exists():
        OUTPUT_DIR.mkdir(parents=True)
    
    book_files = list(BOOKS_DIR.glob("*.json"))
    print(f"Processing {len(book_files)} books...")
    
    index = []
    for bf in book_files:
        try:
            network = extract_network_for_book(bf)
            output_path = OUTPUT_DIR / f"{bf.stem}_network.json"
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(network, f, ensure_ascii=False, indent=2)
            
            index.append({
                "book": network["book"],
                "file": f"{bf.stem}_network.json",
                "node_count": len(network["nodes"]),
                "link_count": len(network["links"])
            })
            print(f"  Done: {network['book']}")
        except Exception as e:
            print(f"  Error {bf.name}: {e}")

    with open(OUTPUT_DIR / "index.json", "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
    
    print(f"\nExtraction complete. Index saved to {OUTPUT_DIR / 'index.json'}")

if __name__ == "__main__":
    main()
