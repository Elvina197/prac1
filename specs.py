"""Спецификации модуля аварийной диагностики скважины (Вариант Б)."""

W_CRITICAL: float = 85.0
DP_MIN_ACTIVE: float = 0.5
J_NORM_DEFAULT: float = 5.5  # Мое J_norm для N=16

def validate_telemetry(q_liq: float, w_pct: float, p_res: float, p_bhp: float) -> bool:
    """Проверяет, что все 4 датчика находятся в допустимых физических границах.

    Args:
        q_liq (float): Дебит жидкости (0..1000 м3/сут).
        w_pct (float): Обводнённость (0..100 %).
        p_res (float): Пластовое давление (5..60 МПа).
        p_bhp (float): Забойное давление (1..60 МПа).

    Returns:
        bool: True, если все показатели в норме, иначе False.
    """
    if not (0 <= q_liq <= 1000):
        return False
    if not (0 <= w_pct <= 100):
        return False
    if not (5 <= p_res <= 60):
        return False
    if not (1 <= p_bhp <= 60):
        return False
    return True

def calc_hydraulics(q_liq: float, p_res: float, p_bhp: float) -> tuple[float, float]:
    """Считает депрессию dP = p_res - p_bhp и продуктивность J = q_liq / dP.
    Если dP <= 0, то J принимается равным 0.0 (защита от деления на ноль).

    Args:
        q_liq (float): Дебит жидкости, м3/сут.
        p_res (float): Пластовое давление, МПа.
        p_bhp (float): Забойное давление, МПа.

    Returns:
        tuple[float, float]: Пара чисел (dP, J).
    """
    dp = p_res - p_bhp
    if dp <= 0:
        prod_index = 0.0
    else:
        prod_index = q_liq / dp
    return dp, prod_index

def determine_status_code(
    drawdown: float, w_pct: float, prod_index: float, j_norm: float = J_NORM_DEFAULT
) -> str:
    """Определяет код состояния скважины по приоритетной цепочке условий.

    Args:
        drawdown (float): Депрессия dP, МПа.
        w_pct (float): Обводнённость W, %.
        prod_index (float): Коэффициент продуктивности J.
        j_norm (float): Нормативный коэффициент J_norm.

    Returns:
        str: Код состояния ('BLOWOUT', 'IDLE', 'WATERED', 'CLOGGED' или 'NORMAL').
    """
    # Челлендж 2: экстренное условие от заказчика
    if w_pct >= 98.0:
        return "CRITICAL_WATER"
    if drawdown < 0.0:
        return "BLOWOUT"
    elif drawdown <= DP_MIN_ACTIVE:
        return "IDLE"
    elif w_pct >= W_CRITICAL:
        return "WATERED"
    elif prod_index < j_norm:
        return "CLOGGED"
    else:
        return "NORMAL"

def route_dispatcher_action(status_code: str) -> str:
    """Переводит код состояния в текстовую команду диспетчеру через match-case.

    Args:
        status_code (str): Код состояния скважины.

    Returns:
        str: Текст команды для диспетчера.
    """
    match status_code:
        case "BLOWOUT":
            return "Авария! Немедленно остановить скважину и вызвать бригаду."
        case "IDLE":
            return "Скважина в простое. Проверить режим работы."
        case "WATERED":
            return "Высокая обводнённость. Рекомендуется ограничить добычу."
        case "CLOGGED":
            return "Кольматация/засорение. Планировать промывку."
        case "CRITICAL_WATER":
            return "Критическая обводнённость! Срочно остановить."
        case "NORMAL":
            return "Режим в норме. Продолжать работу."
        case _:
            return "Неизвестный код состояния."

if __name__ == "__main__":
    # Наши исходные данные для N=16
    my_q, my_w, my_p_res, my_p_bhp = 104.0, 68.0, 22.5, 20.4

    print("Проверка телеметрии:", validate_telemetry(my_q, my_w, my_p_res, my_p_bhp))
    my_dp, my_j = calc_hydraulics(my_q, my_p_res, my_p_bhp)
    print(f"dP = {my_dp:.2f} МПа, J = {my_j:.2f} м3/(сут·МПа)")

    code = determine_status_code(my_dp, my_w, my_j)
    action = route_dispatcher_action(code)
    print(f"Вход: dP={my_dp:.2f}, W={my_w}%, J={my_j:.2f} -> Код: {code}")
    print("Директива:", action)

    # Челлендж 1: проверка help()
    help(calc_hydraulics)

    # Проверка Челленджа 2 (w_pct >= 98)
    code_crit = determine_status_code(my_dp, 99.0, my_j)
    print("Проверка CRITICAL_WATER:", code_crit)