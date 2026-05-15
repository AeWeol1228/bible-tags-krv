import json
from pathlib import Path
from collections import Counter

DATA_DIR = Path(__file__).parent / "data"
OUTPUT_SVG = Path(__file__).parent / "tag_frequency.svg"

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
    
    # SVG 생성 변수
    width = 800
    bar_height = 30
    gap = 10
    margin_left = 150
    margin_right = 100
    margin_top = 50
    margin_bottom = 50
    height = margin_top + margin_bottom + (bar_height + gap) * len(top_30)
    
    max_count = top_30[0][1]
    scale = (width - margin_left - margin_right) / max_count

    svg_lines = [
        f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">',
        f'<rect width="100%" height="100%" fill="#f8f9fa" />',
        f'<text x="{width/2}" y="30" font-family="Arial, sans-serif" font-size="20" font-weight="bold" text-anchor="middle">성경 태그 빈도 상위 30개</text>'
    ]

    for i, (tag, count) in enumerate(top_30):
        y = margin_top + i * (bar_height + gap)
        bar_width = count * scale
        
        # 라벨 (태그)
        svg_lines.append(f'<text x="{margin_left - 10}" y="{y + bar_height/2 + 5}" font-family="Malgun Gothic, Apple SD Gothic Neo, sans-serif" font-size="14" text-anchor="end">{tag}</text>')
        
        # 막대
        svg_lines.append(f'<rect x="{margin_left}" y="{y}" width="{bar_width}" height="{bar_height}" fill="#4dabf7" rx="4" />')
        
        # 수치
        svg_lines.append(f'<text x="{margin_left + bar_width + 5}" y="{y + bar_height/2 + 5}" font-family="Arial, sans-serif" font-size="12" fill="#495057">{count:,}</text>')

    svg_lines.append('</svg>')

    with open(OUTPUT_SVG, "w", encoding="utf-8") as f:
        f.write("\n".join(svg_lines))
    
    print(f"SVG 그래프 저장 완료: {OUTPUT_SVG}")

if __name__ == "__main__":
    main()
