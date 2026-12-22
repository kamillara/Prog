"""Модуль аварийной диагностики скважины (Вариант Б)."""

W_CRITICAL: float = 85.0
W_CRITICAL_MAX: float = 98.0
DP_MIN_ACTIVE: float = 0.5
J_NORM_DEFAULT: float = 4.75


def validate_telemetry(
    q_liq: float, w_pct: float, p_res: float, p_bhp: float
) -> bool:
    """Проверяет допустимые границы показаний четырёх датчиков."""

    return (
        0 <= q_liq <= 1000
        and 0 <= w_pct <= 100
        and 5 <= p_res <= 60
        and 1 <= p_bhp <= 60
    )


def calc_hydraulics(
    q_liq: float, p_res: float, p_bhp: float
) -> tuple[float, float]:
    """Вычисляет депрессию dP и продуктивность J."""

    drawdown = p_res - p_bhp

    if drawdown <= 0:
        productivity = 0.0
    else:
        productivity = q_liq / drawdown

    return drawdown, productivity


def determine_status_code(
    drawdown: float,
    w_pct: float,
    prod_index: float,
    j_norm: float = J_NORM_DEFAULT
) -> str:
    """Определяет состояние скважины по приоритету условий.

    CRITICAL_WATER: W >= 98%.
    BLOWOUT: dP < 0.
    IDLE: dP <= 0.5.
    WATERED: W >= 85%.
    CLOGGED: J < J_norm.
    NORMAL: остальные случаи.
    """

    if drawdown < 0.0:
        return "BLOWOUT"
    elif drawdown <= DP_MIN_ACTIVE:
        return "IDLE"
    elif w_pct >= W_CRITICAL_MAX:
        return "CRITICAL_WATER"
    elif w_pct >= W_CRITICAL:
        return "WATERED"
    elif prod_index < j_norm:
        return "CLOGGED"
    else:
        return "NORMAL"


def route_dispatcher_action(status_code: str) -> str:
    """Переводит код состояния в команду диспетчеру."""

    match status_code:
        case "BLOWOUT":
            return "АВАРИЯ: немедленно остановить скважину!"
        case "IDLE":
            return "Скважина неактивна. Проверить давление."
        case "CRITICAL_WATER":
            return "КРИТИЧЕСКАЯ ОБВОДНЁННОСТЬ: срочно остановить скважину!"
        case "WATERED":
            return "Высокая обводнённость. Направить на проверку."
        case "CLOGGED":
            return "Возможное засорение. Проверить оборудование."
        case "NORMAL":
            return "Скважина работает нормально."
        case _:
            return "Неизвестный код состояния."


if __name__ == "__main__":

    # Индивидуальные данные для N = 25
    q_liq = 60.0
    w_pct = 95.0
    p_res = 27.0
    p_bhp = 16.8

    print("АВАРИЙНАЯ ДИАГНОСТИКА СКВАЖИНЫ")
    print("-" * 40)

    if validate_telemetry(q_liq, w_pct, p_res, p_bhp):

        drawdown, productivity = calc_hydraulics(
            q_liq, p_res, p_bhp
        )

        status = determine_status_code(
            drawdown, w_pct, productivity
        )

        action = route_dispatcher_action(status)

        print(f"Дебит жидкости: {q_liq} м3/сут")
        print(f"Обводнённость: {w_pct}%")
        print(f"Пластовое давление: {p_res} МПа")
        print(f"Забойное давление: {p_bhp} МПа")
        print(f"Депрессия: {drawdown:.2f} МПа")
        print(f"Продуктивность: {productivity:.2f}")
        print(f"Норматив J: {J_NORM_DEFAULT}")
        print(f"Код состояния: {status}")
        print(f"Команда диспетчеру: {action}")

    else:
        print("Ошибка: показания датчиков вне допустимых границ.")

    print("\nПроверка челленджа № 2:")
    print(
        "При W = 98%:",
        determine_status_code(10.2, 98.0, 5.88)
    )

    print("\nДокументация функции:")
    help(calc_hydraulics)
