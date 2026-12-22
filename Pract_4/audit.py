"""ПР № 4, вариант Б: энергоаудит, k·σ, сортировка вставками и бинарный поиск."""
from pathlib import Path
from typing import Any
from loader import FLOOR_ID, KNOWN_ROOMS, N, load_meters

Record = dict[str, Any]
POWER_MAX = 6.0 + 0.5 * (N % 8)
WATER_MAX = 40.0 + 5.0 * (N % 6)
TEMP_MIN = 18.0
TEMP_MAX = 25.0 + float(N % 4)
K_SIGMA = 2.5 + 0.5 * (N % 2)


def median(values: list[float]) -> float:
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


def insertion_sort_desc(pairs: list[tuple[str, int]]) -> list[tuple[str, int]]:
    result = list(pairs)
    for i in range(1, len(result)):
        current = result[i]
        j = i - 1
        while j >= 0 and result[j][1] < current[1]:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = current
    return result


def binary_search(sorted_rooms: list[str], target: str) -> int:
    left, right = 0, len(sorted_rooms) - 1
    while left <= right:
        middle = (left + right) // 2
        if sorted_rooms[middle] == target:
            return middle
        if sorted_rooms[middle] < target:
            left = middle + 1
        else:
            right = middle - 1
    return -1


def find_sigma_outliers(records: list[Record], k: float) -> list[str]:
    by_room: dict[str, list[Record]] = {}
    for record in records:
        by_room.setdefault(record["room_id"], []).append(record)
    alerts = []
    for room in sorted(by_room):
        values = [record["power_kwh"] for record in by_room[room]]
        average = sum(values) / len(values)
        sigma = (sum((value - average) ** 2 for value in values) / len(values)) ** 0.5
        if sigma == 0:
            continue
        for record in by_room[room]:
            z_score = (record["power_kwh"] - average) / sigma
            if abs(z_score) > k:
                alerts.append(
                    f"{record['timestamp']} ауд. {room}: {record['power_kwh']:.2f} кВт*ч (z={z_score:.1f})"
                )
    return alerts


def find_violations(records: list[Record]) -> list[Record]:
    violations = []
    for record in records:
        if record["power_kwh"] > POWER_MAX:
            violations.append({**record, "type": "СВЕТ_ПЕРЕРАСХОД"})
        if record["water_l"] > WATER_MAX:
            violations.append({**record, "type": "ВОДА_ПРОТЕЧКА"})
        if not TEMP_MIN <= record["temp_c"] <= TEMP_MAX:
            violations.append({**record, "type": "ТЕМП_НАРУШЕНИЕ"})
    return violations


def build_report(records: list[Record], error_count: int, violations: list[Record]) -> str:
    by_room: dict[str, list[Record]] = {}
    for record in records:
        by_room.setdefault(record["room_id"], []).append(record)
    counts: dict[str, int] = {}
    for violation in violations:
        room = violation["room_id"]
        counts[room] = counts.get(room, 0) + 1

    lines = [
        "=" * 70,
        f"АКТ ЭНЕРГОАУДИТА КОРПУСА № 12 · ЭТАЖ {FLOOR_ID} (Вариант Б, N={N})",
        "=" * 70,
        f"1. ЗАГРУЗКА CSV: принято {len(records)} | отсеяно в errors.log: {error_count}",
        "\n2. СВОДКА ПО АУДИТОРИЯМ:",
    ]
    for room in sorted(by_room):
        room_records = by_room[room]
        power = [record["power_kwh"] for record in room_records]
        water = [record["water_l"] for record in room_records]
        lines.append(
            f"   Ауд. {room}: свет ср. {sum(power)/len(power):.2f} / мед. {median(power):.2f} кВт*ч | "
            f"вода {sum(water):.0f} л"
        )

    lines.append(f"\n3. РЕЙТИНГ НАРУШЕНИЙ (сортировка вставками, всего {len(violations)} случаев):")
    for number, (room, count) in enumerate(insertion_sort_desc(list(counts.items())), start=1):
        types = sorted({item["type"] for item in violations if item["room_id"] == room})
        lines.append(f"   {number}. Ауд. {room} — {count} ч ({', '.join(types)})")

    power_rooms = {item["room_id"] for item in violations if item["type"] == "СВЕТ_ПЕРЕРАСХОД"}
    temp_rooms = {item["room_id"] for item in violations if item["type"] == "ТЕМП_НАРУШЕНИЕ"}
    lines.extend([
        "\n4. ВЫБОРКИ НА МНОЖЕСТВАХ (set):",
        f"   Свет И температура (P & T): {sorted(power_rooms & temp_rooms) or 'нет'}",
        f"   Без пороговых нарушений: {sorted(KNOWN_ROOMS - set(counts)) or 'нет'}",
        f"\n5. ТИХИЕ СТАТИСТИЧЕСКИЕ ВСПЛЕСКИ (правило {K_SIGMA}·σ):",
    ])
    alerts = find_sigma_outliers(records, K_SIGMA)
    lines.extend([f"   ! {alert}" for alert in alerts] or ["   Не обнаружены."])
    lines.append("=" * 70)
    return "\n".join(lines)


def main() -> None:
    assert median([5.0, 1.0, 3.0]) == 3.0
    sample = [5.0, 1.0, 3.0]
    median(sample)
    assert sample == [5.0, 1.0, 3.0]
    assert median([4.0, 1.0, 3.0, 2.0]) == 2.5
    sorted_rooms = sorted(KNOWN_ROOMS)
    assert binary_search(sorted_rooms, sorted_rooms[2]) == 2
    assert binary_search(sorted_rooms, "12-999") == -1

    records, errors = load_meters("meters.csv")
    violations = find_violations(records)
    while True:
        print(f"\n--- МЕНЮ ЭНЕРГОАУДИТА ({FLOOR_ID}) ---")
        print("1 - Итоги импорта CSV")
        print("2 - Поиск аудитории")
        print("3 - Всплески k·σ")
        print("4 - Сформировать акт report.txt")
        print("0 - Выход")
        match input("Ваш выбор: ").strip():
            case "1":
                print(f"Принято: {len(records)}, в карантине errors.log: {len(errors)}")
            case "2":
                room = input("Введите номер аудитории: ").strip()
                position = binary_search(sorted_rooms, room)
                if position >= 0:
                    count = sum(1 for item in violations if item["room_id"] == room)
                    print(f"[Найдена за O(log n)] Ауд. {room}: нарушений — {count}")
                else:
                    print("Аудитория не числится на этаже!")
            case "3":
                alerts = find_sigma_outliers(records, K_SIGMA)
                for alert in alerts:
                    print("!", alert)
                if not alerts:
                    print("Статистические всплески не обнаружены.")
            case "4":
                report = build_report(records, len(errors), violations)
                Path("report.txt").write_text(report, encoding="utf-8")
                print(report)
                print("[OK] Акт сохранён в report.txt!")
            case "0":
                print("Работа завершена.")
                break
            case _:
                print("Неизвестная команда, введите цифру от 0 до 4.")


if __name__ == "__main__":
    main()
