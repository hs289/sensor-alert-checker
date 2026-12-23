import csv
from pathlib import Path

THRESHOLD = 58
CSV_PATH = Path(__file__).resolve().with_name("sensor_log.csv")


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


if __name__ == "__main__":
    main()
