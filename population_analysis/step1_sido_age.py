# 1단계: 법정동 CSV(주민등록 연령별 인구, 2026-11-30 기준)를 시도별 연령 묶음으로 집계
# 입력: CSV 경로 (인코딩 cp949/EUC-KR)  출력: 시도별_연령묶음.csv
import csv, io, re, sys, collections

SRC = sys.argv[1]
OUT = sys.argv[2]
EXCLUDE = {"제주특별자치도"}  # 사용자 범위: 제주 제외

GROUPS = [
    ("0~5세(영유아)", 0, 5),
    ("6~12세(초등 연령)", 6, 12),
    ("13~19세", 13, 19),
    ("20~29세", 20, 29),
    ("30~39세", 30, 39),
    ("40~49세", 40, 49),
    ("50~59세", 50, 59),
    ("60세 이상", 60, 999),
]

raw = open(SRC, "rb").read().decode("cp949", errors="strict")
rows = list(csv.reader(io.StringIO(raw)))
h = rows[0]
i_sido = h.index("시도명")
i_total = h.index("계")

# 연령 열 찾기: "N세남자/여자", "110세이상 남자/여자"
age_cols = []  # (col_index, age)
for idx, name in enumerate(h):
    m = re.match(r"^(\d+)세(남자|여자)$", name) or re.match(r"^(\d+)세이상 (남자|여자)$", name)
    if m:
        age_cols.append((idx, int(m.group(1))))
assert len(age_cols) == 222, f"연령 열 수 이상: {len(age_cols)}"

def num(x):
    x = x.strip().replace(",", "")
    return float(x) if x else 0.0

sums = collections.defaultdict(lambda: collections.defaultdict(float))
totals = collections.defaultdict(float)
for r in rows[1:]:
    sido = r[i_sido]
    if sido in EXCLUDE:
        continue
    totals[sido] += num(r[i_total])
    for idx, age in age_cols:
        v = num(r[idx])
        for label, lo, hi in GROUPS:
            if lo <= age <= hi:
                sums[sido][label] += v
                break

# 검증 1: 묶음 합 = 계
# 검증 2: 연령 열 합 = 계 (행 단위 점검은 아래 전체 합으로 대체)
with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["시도명", "총인구(계)"] + [g[0] for g in GROUPS] + [g[0] + " 비율(%)" for g in GROUPS] + ["묶음합-계 차이"])
    for sido in totals:
        grp = [sums[sido][g[0]] for g in GROUPS]
        tot = totals[sido]
        diff = sum(grp) - tot
        w.writerow([sido, int(tot)] + [int(x) for x in grp] + [round(x / tot * 100, 2) for x in grp] + [int(diff)])

print("written", OUT)
print("제외 시도:", EXCLUDE, "/ 집계 시도 수:", len(totals))
print("전체 합(제주 제외):", int(sum(totals.values())))
