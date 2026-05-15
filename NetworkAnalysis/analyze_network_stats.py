import json
from pathlib import Path
from collections import Counter
import math

DATA_DIR = Path(__file__).parent / "data"

def analyze_book(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    nodes = data.get("nodes", [])
    links = data.get("links", [])
    
    if not nodes:
        return None

    num_nodes = len(nodes)
    num_links = len(links)
    
    # Degree calculation
    degrees = Counter()
    for link in links:
        degrees[link["source"]] += 1
        degrees[link["target"]] += 1
    
    avg_degree = sum(degrees.values()) / num_nodes if num_nodes > 0 else 0
    max_degree = max(degrees.values()) if degrees else 0
    top_hubs = sorted(degrees.items(), key=lambda x: x[1], reverse=True)[:5]
    
    return {
        "book": data["book"],
        "nodes": num_nodes,
        "links": num_links,
        "avg_degree": round(avg_degree, 2),
        "max_degree": max_degree,
        "top_hubs": top_hubs
    }

def main():
    network_files = list(DATA_DIR.glob("*_network.json"))
    results = []
    
    for bf in network_files:
        stats = analyze_book(bf)
        if stats and stats["nodes"] > 10: # 소형 서신서 제외
            results.append(stats)
    
    # 중요도가 높은 책들 위주로 출력 (링크 수 기준)
    sorted_results = sorted(results, key=lambda x: x["links"], reverse=True)
    
    print(f"{'성경':<10} | {'노드':<5} | {'간선':<6} | {'평균차수':<6} | {'주요 허브 (Hubs)'}")
    print("-" * 70)
    for r in sorted_results[:10]:
        hubs = ", ".join([h[0].replace("#", "") for h in r["top_hubs"][:3]])
        print(f"{r['book']:<10} | {r['nodes']:<5} | {r['links']:<7} | {r['avg_degree']:<8} | {hubs}")

if __name__ == "__main__":
    main()
