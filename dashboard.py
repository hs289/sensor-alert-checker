import csv
from html import escape
from pathlib import Path

THRESHOLD = 58
CSV_PATH = Path(__file__).resolve().with_name("sensor_log.csv")


def write_report(records):
    ordered = sorted(records, key=lambda record: record[0])
    count = len(ordered)
    alarms = sum(temp > THRESHOLD for _, temp in ordered)
    average = f"{sum(temp for _, temp in ordered) / count:.1f}도" if count else "기록 없음"
    if count:
        peak_time, peak = max(records, key=lambda record: record[1])
        highest = f"{peak:.1f}도 ({escape(peak_time)})"
    else:
        highest = "기록 없음"

    low = min([0, THRESHOLD] + [temp for _, temp in ordered])
    high = max([THRESHOLD, 1] + [temp for _, temp in ordered])
    scale = high - low
    zero = (0 - low) / scale * 100
    bars = []
    rows = []
    for time, temp in ordered:
        label = escape(time)
        alarm = temp > THRESHOLD
        status = "경보" if alarm else "정상"
        color = "alarm" if alarm else "normal"
        position = (temp - low) / scale * 100
        left = min(zero, position)
        width = abs(position - zero)
        bars.append(
            f'<div class="chart-row"><span>{label}</span>'
            f'<div class="track"><div class="bar {color}" '
            f'style="left:{left:.4f}%;width:{width:.4f}%"></div></div>'
            f'<span>{temp:.1f}도 {status if alarm else ""}</span></div>'
        )
        rows.append(
            f'<tr><td>{label}</td><td>{temp:.1f}도</td>'
            f'<td class="{color}">{status}</td></tr>'
        )

    chart = "".join(bars) or "<p>기록 없음</p>"
    table = "".join(rows) or '<tr><td colspan="3">기록 없음</td></tr>'
    html = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>우리 공장 온도 관제판</title>
<style>
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: #eff6ff; color: #172554; font-family: system-ui, sans-serif; }}
main {{ max-width: 1100px; margin: auto; padding: 24px; }}
header {{ background: #1d4ed8; color: white; padding: 24px; border-radius: 12px; }}
h1 {{ margin: 0; font-size: 1.8rem; }}
h2 {{ font-size: 1.2rem; }}
.cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin: 20px 0; }}
.card, section.panel {{ background: white; padding: 20px; border-radius: 12px; border: 1px solid #dbeafe; }}
.card strong {{ display: block; margin-top: 8px; font-size: 1.3rem; }}
.panel {{ margin-top: 16px; }}
.chart-row {{ display: grid; grid-template-columns: 60px minmax(0, 1fr) 110px; gap: 10px; align-items: center; margin: 12px 0; }}
.track {{ position: relative; height: 20px; background: #e2e8f0; border-radius: 4px; }}
.bar {{ position: absolute; height: 100%; border-radius: 4px; }}
.bar.normal {{ background: #2563eb; }}
.bar.alarm {{ background: #dc2626; }}
td.alarm {{ color: #b91c1c; font-weight: bold; }}
table {{ width: 100%; border-collapse: collapse; }}
th, td {{ padding: 12px; border-bottom: 1px solid #dbeafe; text-align: left; }}
th {{ background: #eff6ff; }}
</style>
</head>
<body><main>
<header><h1>우리 공장 온도 관제판</h1></header>
<div class="cards">
<div class="card">기록 수<strong>{count}건</strong></div>
<div class="card">평균 온도<strong>{average}</strong></div>
<div class="card">최고 온도 및 시간<strong>{highest}</strong></div>
<div class="card">경보 수<strong>{alarms}회</strong></div>
</div>
<section class="panel"><h2>시간별 온도 막대 그래프</h2>
<p>파란색: 정상 · 빨간색: {THRESHOLD}도 초과 | 범위: {low:g} ~ {high:g}도</p>
{chart}
</section>
<section class="panel"><h2>전체 기록</h2>
<table><thead><tr><th scope="col">시간</th><th scope="col">온도</th><th scope="col">상태</th></tr></thead>
<tbody>{table}</tbody></table>
</section>
</main></body></html>
"""
    CSV_PATH.with_name("report.html").write_text(html, encoding="utf-8")


def main():
    with CSV_PATH.open(newline="", encoding="utf-8-sig") as file:
        records = [
            (row["시간"], float(row["온도"]))
            for row in csv.DictReader(file)
        ]

    print("우리 공장 온도 관제판")
    print(f"기록 수: {len(records)}건")

    if not records:
        print("평균 온도: 기록 없음")
        print("최고 온도 및 시간: 기록 없음")
        print(f"기준값 {THRESHOLD}도 초과 횟수: 0회")
        write_report(records)
        return

    average = sum(temperature for _, temperature in records) / len(records)
    peak_time, peak_temperature = max(records, key=lambda record: record[1])
    exceeded_count = sum(temperature > THRESHOLD for _, temperature in records)

    print(f"평균 온도: {average:.1f}도")
    print(f"최고 온도 및 시간: {peak_temperature:.1f}도 ({peak_time})")
    print(f"기준값 {THRESHOLD}도 초과 횟수: {exceeded_count}회")

    for time, temperature in sorted(records, key=lambda record: record[0]):
        bar = "■" * max(0, int(temperature - 45))
        alarm = " 경보" if temperature > THRESHOLD else ""
        print(f"{time} {temperature:.1f}도 {bar}{alarm}")

    write_report(records)


if __name__ == "__main__":
    main()
