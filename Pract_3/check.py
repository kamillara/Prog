"""Автоматическая проверка сервиса приёма пакета телеметрии."""

from service import check

N = 25
K = 8 + N % 5


def report(case, expected, actual):
    status = "PASS" if actual == expected else "FAIL"
    print(case, expected, actual, status, sep=" | ")


print(f"N = {N}; вместимость K = {K}")
print("ID | ожидание | факт | статус")

cases = [
    ([0, 60], "OK"),
    ([30] * K, "OK"),
    (None, "TYPE"),
    ([], "EMPTY"),
    ([30, True], "BAD_ITEM"),
    ([61], "BAD_ITEM"),
    ([-1], "BAD_ITEM"),
    ([None] * (K + 1), "OVERLOAD"),
]

for i, (values, expected) in enumerate(cases, 1):
    report(f"Б-{i:02}", expected, check(values, K))

# Стресс: пакет в 1000 раз больше допустимой вместимости.
stress_result = check([30] * (1000 * K), K)
report("Б-09", "OVERLOAD", stress_result)

# Восстановление: после перегрузки отправляем ровно K допустимых измерений.
recovery_result = check([30] * K, K)
report("Б-10", "OK", recovery_result)
