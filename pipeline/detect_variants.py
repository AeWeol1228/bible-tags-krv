"""태그 정규화 후보 자동 탐지 → tag_clusters_draft.json 생성"""
import json
from pathlib import Path
from collections import defaultdict

FREQ_PATH = Path(__file__).parent.parent / "data" / "tags" / "frequency.json"
OUT_PATH = Path(__file__).parent.parent / "data" / "tags" / "clusters_draft.json"

with open(FREQ_PATH, encoding="utf-8") as f:
    data = json.load(f)

tags = data["tags"]  # {tag: count}
tag_set = set(tags)

# ---------- 헬퍼 ----------
def bare(tag):
    return tag.lstrip("#")

def freq(tag):
    return tags.get(tag, 0)

# ---------- 패턴 1: 동사형 → 명사형 ----------
# #X하다 / #X이다 / #X다 → #X (명사)
VERB_SUFFIXES = ["하다", "이다", "되다", "이되다"]

verb_noun_pairs = []
for tag in tag_set:
    b = bare(tag)
    for suf in VERB_SUFFIXES:
        if b.endswith(suf):
            noun_candidate = "#" + b[: -len(suf)]
            if noun_candidate in tag_set:
                verb_noun_pairs.append((tag, noun_candidate, freq(tag), freq(noun_candidate)))

verb_noun_pairs.sort(key=lambda x: -(x[2] + x[3]))

# ---------- 패턴 2: 접미사 변형 ----------
# #X하다 vs #X, #Xing vs #X style
# 예: #대답하다(90) + #대답(63) = 153 → merge to #대답
# 예: #기도하다(64) + #기도(58) = 122 → merge to #기도

# ---------- 패턴 3: 포함 관계 (prefix/suffix) ----------
# #예수그리스도(37) → #예수(1290)
# #예수님 → #예수
# 짧은 태그가 긴 태그의 접두사인 경우
prefix_pairs = []
tag_list = sorted(tag_set, key=lambda t: len(t))
for i, short_tag in enumerate(tag_list):
    if freq(short_tag) < 5:
        continue
    sb = bare(short_tag)
    for long_tag in tag_list[i+1:]:
        lb = bare(long_tag)
        if lb.startswith(sb) and len(lb) > len(sb) and freq(long_tag) >= 3:
            prefix_pairs.append((long_tag, short_tag, freq(long_tag), freq(short_tag)))

prefix_pairs.sort(key=lambda x: -x[2])

# ---------- 패턴 4: 빈도 1짜리 태그 (정크 후보) ----------
hapax = [t for t, c in tags.items() if c == 1]
rare = [t for t, c in tags.items() if c == 2]

# ---------- 결과 요약 출력 ----------
print(f"전체 고유 태그: {len(tag_set)}")
print(f"빈도 1 (hapax): {len(hapax)}")
print(f"빈도 2 (rare):  {len(rare)}")
print(f"빈도 3+:        {sum(1 for c in tags.values() if c >= 3)}")
print()

print("=== 동사형 ↔ 명사형 쌍 (상위 40) ===")
for verb, noun, vc, nc in verb_noun_pairs[:40]:
    print(f"  {verb}({vc}) → {noun}({nc})  [합계 {vc+nc}]")

print()
print("=== 접두사 포함 쌍 (상위 30) ===")
for long_t, short_t, lc, sc in prefix_pairs[:30]:
    print(f"  {long_t}({lc}) → {short_t}({sc})")

# ---------- draft JSON 생성 ----------
clusters = []

# 동사→명사 (빈도합 5 이상만)
for verb, noun, vc, nc in verb_noun_pairs:
    if vc + nc >= 5:
        clusters.append({
            "canonical": noun,
            "aliases": [verb],
            "reason": "동사→명사 병합",
            "freq_canonical": nc,
            "freq_aliases": {verb: vc},
            "status": "auto",  # auto=검토 필요, confirmed=확정, rejected=제외
        })

# 접두사 포함 (명확한 것만)
KNOWN_PREFIX_MERGES = {
    "#예수그리스도": "#예수",
    "#예수님": "#예수",
    "#하나님의": "#하나님",
    "#주님": "#주",
    "#그리스도예수": "#그리스도",
}
for alias, canonical in KNOWN_PREFIX_MERGES.items():
    if alias in tag_set and canonical in tag_set:
        clusters.append({
            "canonical": canonical,
            "aliases": [alias],
            "reason": "동일 인물/개념 통합",
            "freq_canonical": freq(canonical),
            "freq_aliases": {alias: freq(alias)},
            "status": "auto",
        })

out = {
    "description": "태그 정규화 후보 초안 — status를 confirmed/rejected로 수정 후 apply_normalization.py 실행",
    "stats": {
        "total_unique": len(tag_set),
        "hapax_count": len(hapax),
        "rare_count": len(rare),
        "clusters_proposed": len(clusters),
    },
    "clusters": clusters,
    "hapax_tags": sorted(hapax),
}

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"\n저장 완료: {OUT_PATH}")
print(f"제안된 클러스터: {len(clusters)}개")
