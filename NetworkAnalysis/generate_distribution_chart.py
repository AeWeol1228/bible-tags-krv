import json
from pathlib import Path
from collections import Counter
import matplotlib.pyplot as plt

# 한글 폰트 설정
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

DATA_DIR = Path(__file__).parent / "data"
OUTPUT_IMAGE = Path(__file__).parent / "tag_distribution.png"

def main():
    tag_frequencies = Counter()
    
    # 모든 네트워크 JSON 파일에서 태그별 전체 등장 횟수 수집
    network_files = list(DATA_DIR.glob("*_network.json"))
    for file_path in network_files:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            for node in data.get("nodes", []):
                tag_frequencies[node["id"]] += node["count"]

    if not tag_frequencies:
        print("데이터가 없습니다.")
        return

    # 빈도수(x)별 단어수(y) 계산
    # 예: 5번 등장한 단어가 100개라면 x=5, y=100
    distribution = Counter(tag_frequencies.values())
    
    # 그래프를 그리기 위해 데이터 정렬
    sorted_x = sorted(distribution.keys())
    sorted_y = [distribution[x] for x in sorted_x]

    plt.figure(figsize=(10, 6))
    
    # 산점도와 선 그래프 병행 (로그 스케일 적용 여부 검토)
    plt.plot(sorted_x, sorted_y, 'o-', markersize=4, alpha=0.7, color='royalblue')
    
    plt.title('태그 등장 횟수별 단어 수 분포')
    plt.xlabel('등장 횟수 (Frequency)')
    plt.ylabel('단어 수 (Number of Tags)')
    
    # 롱테일 분포가 심할 경우를 대비해 로그 스케일 적용 (필요시 주석 해제)
    # plt.xscale('log')
    # plt.yscale('log')
    
    plt.grid(True, which="both", ls="-", alpha=0.3)
    
    # 주요 통계 표시
    plt.annotate(f'최대 빈도: {max(sorted_x)}', xy=(max(sorted_x), 1), xytext=(max(sorted_x)*0.7, max(sorted_y)*0.5),
                 arrowprops=dict(facecolor='black', shrink=0.05))

    plt.tight_layout()
    plt.savefig(OUTPUT_IMAGE, dpi=300)
    print(f"분포 그래프 저장 완료: {OUTPUT_IMAGE}")

if __name__ == "__main__":
    main()
