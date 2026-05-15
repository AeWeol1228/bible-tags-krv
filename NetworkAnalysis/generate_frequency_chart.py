import json
from pathlib import Path
from collections import Counter
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# 한글 폰트 설정 (Windows 기준 'Malgun Gothic')
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

DATA_DIR = Path(__file__).parent / "data"
OUTPUT_IMAGE = Path(__file__).parent / "tag_frequency.png"

def main():
    all_tags = Counter()
    
    # 모든 네트워크 JSON 파일 읽기
    network_files = list(DATA_DIR.glob("*_network.json"))
    print(f"총 {len(network_files)}개 파일 분석 중...")
    
    for file_path in network_files:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            for node in data.get("nodes", []):
                tag = node["id"].replace("#", "")
                all_tags[tag] += node["count"]

    if not all_tags:
        print("분석할 태그 데이터가 없습니다.")
        return

    # 상위 30개 추출
    top_30 = all_tags.most_common(30)
    tags, counts = zip(*top_30[::-1])  # 역순으로 정렬 (그래프 상단에 높은 빈도)

    # 그래프 생성
    plt.figure(figsize=(12, 10))
    bars = plt.barh(tags, counts, color='skyblue')
    
    plt.xlabel('빈도수')
    plt.ylabel('태그')
    plt.title('성경 태그 빈도 상위 30개')
    plt.grid(axis='x', linestyle='--', alpha=0.7)

    # 바 끝에 수치 표시
    for bar in bars:
        width = bar.get_width()
        plt.text(width + 5, bar.get_y() + bar.get_height()/2, 
                 f'{int(width):,}', va='center')

    plt.tight_layout()
    plt.savefig(OUTPUT_IMAGE, dpi=300)
    print(f"그래프 저장 완료: {OUTPUT_IMAGE}")

if __name__ == "__main__":
    main()
