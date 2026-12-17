# 2단계: 전국 법정동 CSV(2026-11-30)를 읍면동 단위로 묶고, 시도→시군구→읍면동을 골라 보는 HTML을 만든다.
# 입력: 법정동 CSV (cp949)  출력: 시군구_읍면동_선택.html
# 키: 시군구 = 법정동코드 앞 5자리, 읍면동 = 앞 8자리 (리 단위 행은 읍면동으로 합산)
import csv, io, re, sys, json, collections

SRC, OUT = sys.argv[1], sys.argv[2]
EXCLUDE = {"제주특별자치도"}
GROUPS = [("0~5세", 0, 5), ("6~12세", 6, 12), ("13~19세", 13, 19), ("20~29세", 20, 29),
          ("30~39세", 30, 39), ("40~49세", 40, 49), ("50~59세", 50, 59), ("60세 이상", 60, 999)]

raw = open(SRC, "rb").read().decode("cp949")
rows = list(csv.reader(io.StringIO(raw)))
h = rows[0]
i_code, i_sido, i_sgg, i_emd, i_total = (h.index(x) for x in ["법정동코드", "시도명", "시군구명", "읍면동명", "계"])
age_cols = []
for idx, name in enumerate(h):
    m = re.match(r"^(\d+)세(남자|여자)$", name) or re.match(r"^(\d+)세이상 (남자|여자)$", name)
    if m:
        age_cols.append((idx, int(m.group(1))))
assert len(age_cols) == 222

def num(x):
    x = x.strip().replace(",", "")
    return float(x) if x else 0.0

# agg[(시도, 시군구코드, 시군구명, 읍면동코드, 읍면동명)] = [총인구, 그룹별 인구...]
agg = {}
for r in rows[1:]:
    if r[i_sido] in EXCLUDE:
        continue
    key = (r[i_sido], r[i_code][:5], r[i_sgg], r[i_code][:8], r[i_emd])
    if key not in agg:
        agg[key] = [0.0] * (len(GROUPS) + 1)
    a = agg[key]
    a[0] += num(r[i_total])
    for idx, age in age_cols:
        v = num(r[idx])
        for gi, (_, lo, hi) in enumerate(GROUPS):
            if lo <= age <= hi:
                a[gi + 1] += v
                break

# 검증: 그룹 합 = 총인구
bad = [k for k, a in agg.items() if abs(sum(a[1:]) - a[0]) > 0.5]
assert not bad, f"묶음 합 불일치 {len(bad)}건"

# JSON 구조: {시도: {시군구명|코드: {name, dongs: [[name, total, g...], ...]}}}
tree = collections.OrderedDict()
for (sido, sgg_code, sgg, emd_code, emd), a in sorted(agg.items()):
    s = tree.setdefault(sido, collections.OrderedDict())
    g = s.setdefault(sgg_code, {"name": sgg, "dongs": []})
    g["dongs"].append([emd, int(a[0])] + [int(x) for x in a[1:]])

data_json = json.dumps({"groups": [g[0] for g in GROUPS], "tree": tree}, ensure_ascii=False)
print("시도", len(tree), "시군구", sum(len(v) for v in tree.values()), "읍면동", len(agg))

page = open(__file__.replace("make_drilldown_step2.py", "drilldown_template.html"), encoding="utf-8").read()
page = page.replace("__DATA__", data_json)
open(OUT, "w", encoding="utf-8").write(page)
print("written", OUT)
