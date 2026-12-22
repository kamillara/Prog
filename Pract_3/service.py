"""Приём пакета телеметрии давления."""

def check(values, capacity):
    """Проверяет пакет измерений целиком и возвращает код результата."""

    if not isinstance(values, list):
        return "TYPE"

    if not values:
        return "EMPTY"

    if len(values) > capacity:
        return "OVERLOAD"

    for value in values:
        if type(value) not in (int, float) or not 0 <= value <= 60:
            return "BAD_ITEM"

    return "OK"
