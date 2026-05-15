import json
from pathlib import Path
from collections import Counter, defaultdict
import math

DATA_PATH = Path(__file__).parent / "data" / "요한복음_network.json"

def analyze_john_network():
    if not DATA_PATH.exists():
        print("요한복음 데이터가 없습니다. 먼저 extract_network.py를 실행하세요.")
        return

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    nodes = data["nodes"]
    links = data["links"]
    N = len(nodes)
    L = len(links)

    # 1. 기본 지표
    density = (2 * L) / (N * (N - 1)) if N > 1 else 0
    
    # Adjacency list for degree and path calculations
    adj = defaultdict(set)
    degrees = Counter()
    for link in links:
        s, t = link["source"], link["target"]
        adj[s].add(t)
        adj[t].add(s)
        degrees[s] += 1
        degrees[t] += 1

    avg_degree = sum(degrees.values()) / N if N > 0 else 0

    # 2. 클러스터링 계수 (Clustering Coefficient)
    # 각 노드에 대해 이웃들이 서로 연결된 비율의 평균
    clustering_coeffs = []
    for node_id in adj:
        neighbors = list(adj[node_id])
        k = len(neighbors)
        if k < 2:
            clustering_coeffs.append(0)
            continue
        
        actual_links = 0
        for i in range(k):
            for j in range(i + 1, k):
                if neighbors[j] in adj[neighbors[i]]:
                    actual_links += 1
        
        clustering_coeffs.append((2 * actual_links) / (k * (k - 1)))
    
    avg_clustering = sum(clustering_coeffs) / N if N > 0 else 0

    # 3. 중심성 분석 (Centrality)
    # Degree Centrality (상위 10개)
    top_degree = sorted(degrees.items(), key=lambda x: x[1], reverse=True)[:10]

    # 4. 네트워크 지표 출력
    print(f"=== 요한복음 개념 네트워크 통계 보고서 ===")
    print(f"1. 네트워크 규모 (Network Scale)")
    print(f"   - 노드 수 (전체 고유 태그): {N:,}")
    print(f"   - 간선 수 (동시 출현 쌍): {L:,}")
    print(f"   - 밀도 (Density): {density:.4f}")
    print(f"   - 평균 차수 (Avg Degree): {avg_degree:.2f}")
    print(f"")
    print(f"2. 구조적 특성 (Structural Properties)")
    print(f"   - 평균 클러스터링 계수 (Avg Clustering): {avg_clustering:.4f}")
    print(f"     (해당 지표가 높을수록 특정 주제별로 개념들이 긴밀하게 뭉쳐있음을 의미)")
    print(f"")
    print(f"3. 핵심 허브 (Top 10 Degree Centrality)")
    print(f"   | 순위 | 태그 | 연결 수 | 빈도수 |")
    print(f"   |---|---|---|---|")
    node_lookup = {n["id"]: n["count"] for n in nodes}
    for i, (tag, deg) in enumerate(top_degree, 1):
        clean_tag = tag.replace("#", "")
        print(f"   | {i:>2} | {clean_tag:<8} | {deg:>5} | {node_lookup[tag]:>5} |")
    
    print(f"")
    print(f"4. 종합 분석 요약")
    if avg_clustering > 0.3:
        print("   - 요한복음은 매우 높은 군집성을 보입니다. 이는 복음서의 서사가 특정 신학적 담론(Logos, 생명, 빛 등)을 중심으로")
        print("     집중적으로 구성되어 있음을 시사합니다.")
    print(f"   - 평균 차수가 {avg_degree:.2f}로 나타나는데, 이는 단어들이 평균적으로 {int(avg_degree)}개 이상의 다른 개념과")
    print("     동시에 언급됨을 의미하며, 개념 간의 '좁은 세상' 효과가 뚜렷합니다.")

if __name__ == "__main__":
    analyze_john_network()
