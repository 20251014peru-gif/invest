# 1단계 결과를 정적 HTML 막대 그래프로 만든다 (외부 라이브러리 없음, 오프라인 열람 가능)
# 입력: 시도별_연령묶음_2026-11.csv  출력: 시각화_시도별_연령_2026-11.html
import csv, sys, html

SRC, OUT = sys.argv[1], sys.argv[2]
with open(SRC, encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

GROUPS = ["0~5세(영유아)", "6~12세(초등 연령)", "13~19세", "20~29세",
          "30~39세", "40~49세", "50~59세", "60세 이상"]
# 사용자 관심 연령은 진한 색, 나머지는 옅은 회색 계열
COLORS = {
    "0~5세(영유아)": "#cfd8dc", "6~12세(초등 연령)": "#90a4ae",
    "13~19세": "#b0bec5", "20~29세": "#78909c",
    "30~39세": "#1e88e5", "40~49세": "#43a047", "50~59세": "#fb8c00",
    "60세 이상": "#e0e0e0",
}
KEY = {"30~39세", "40~49세", "50~59세", "6~12세(초등 연령)"}

data = []
for r in rows:
    tot = float(r["총인구(계)"])
    pct = {g: float(r[g]) / tot * 100 for g in GROUPS}
    data.append((r["시도명"], int(tot), pct))
data.sort(key=lambda x: -x[2]["30~39세"])  # 30대 비율 높은 순

def seg(g, p):
    label = f"{p:.1f}%" if p >= 4 else ""
    weight = "700" if g in KEY else "400"
    return (f'<div class="seg" style="width:{p:.2f}%;background:{COLORS[g]};'
            f'font-weight:{weight}" title="{html.escape(g)} {p:.2f}%">{label}</div>')

bars = []
for name, tot, pct in data:
    segs = "".join(seg(g, pct[g]) for g in GROUPS)
    bars.append(f'<div class="row"><div class="name">{html.escape(name)}'
                f'<div class="sub">{tot:,}명</div></div><div class="bar">{segs}</div></div>')

legend = "".join(
    f'<span class="lg"><i style="background:{COLORS[g]}"></i>{g}{" ★" if g in KEY else ""}</span>'
    for g in GROUPS)

page = f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<title>시도별 연령 구조 (2026.11, 제주 제외)</title>
<style>
 body{{font-family:-apple-system,"Malgun Gothic",sans-serif;margin:24px;color:#222;max-width:1100px}}
 h1{{font-size:20px;margin:0 0 4px}} .desc{{color:#666;font-size:13px;margin-bottom:14px}}
 .legend{{margin:10px 0 18px;font-size:13px}} .lg{{margin-right:14px;white-space:nowrap}}
 .lg i{{display:inline-block;width:12px;height:12px;margin-right:4px;vertical-align:middle}}
 .row{{display:flex;align-items:center;margin:6px 0}}
 .name{{width:170px;font-size:14px;font-weight:600}} .sub{{font-size:11px;color:#888;font-weight:400}}
 .bar{{flex:1;display:flex;height:30px;border-radius:3px;overflow:hidden;background:#f5f5f5}}
 .seg{{height:100%;font-size:11px;color:#fff;display:flex;align-items:center;justify-content:center;
      white-space:nowrap;overflow:hidden}}
 .note{{margin-top:20px;font-size:12px;color:#666;line-height:1.6;border-top:1px solid #ddd;padding-top:10px}}
</style></head><body>
<h1>시도별 연령 구조 (2026년 11월, 제주 제외)</h1>
<div class="desc">막대 한 줄 = 시도 총인구 100%. 정렬은 30~39세 비율이 높은 순. ★ 표시는 관심 연령.</div>
<div class="legend">{legend}</div>
{''.join(bars)}
<div class="note">
 자료: 행정안전부 주민등록 인구 (법정동 CSV, 기준 2026-11-30)를 시도별로 집계.<br>
 주의: 주민등록 기준이며 실제 거주와 차이가 있을 수 있음. 6~12세는 초등 연령 근사치.
 전남광주통합특별시는 2026.7.1 신설 통합 지역이라 과거 연도와 직접 비교하지 말 것.
 이 그래프는 한 달 스냅샷이며 월별 변화는 아직 포함하지 않음.
</div>
</body></html>"""

open(OUT, "w", encoding="utf-8").write(page)
print("written", OUT, "rows", len(data))
