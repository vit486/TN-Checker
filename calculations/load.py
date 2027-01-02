import math

# =====================================================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ДЛЯ ОТОБРАЖЕНИЯ ШАГОВ РАСЧЁТА (LaTeX)
# =====================================================================

def _fmt(v):
    """Форматирование числа для подстановки в формулу."""
    return f"{v:g}"

def _two_largest(S_ab, S_bc, S_ca):
    """Две наибольшие междуфазные нагрузки из {Sab, Sbc, Sca}."""
    loads = sorted([S_ab, S_bc, S_ca], reverse=True)
    return loads[0], loads[1]

def calc_snf_star_steps(S_ab, S_bc, S_ca, S_phi=0.0):
    """
    Возвращает список шагов расчёта для звезды (См. РД стр. 15, ф. (3), Приложение 3).
    Каждый шаг: (formula_latex, description)

    Формула (3) РД 34.35.305-79:
        Sн.ф = (S2 / sqrt(3)) * sqrt(1 + K^2 + K) + S_phi,   K = S1 / S2
    где S1, S2 — две наибольшие междуфазные нагрузки.
    Множитель 1/sqrt(3) обязателен, т.к. формула выводится из фазного напряжения
    Uф = Uл / sqrt(3) = 100 / sqrt(3) В (РД стр. 15, Приложение 3; пример 3, стр. 116).

    При отсутствии второй междуфазной нагрузки (S2 = 0) по пределу ф. (3):
        Sн.ф = S1 / sqrt(3) + S_phi
    """
    steps = []
    S1, S2 = _two_largest(S_ab, S_bc, S_ca)
    steps.append((rf"S_1 = \\max(S_{{ab}}, S_{{bc}}, S_{{ca}}) = {_fmt(S1)} В·А", "Наибольшая междуфазная нагрузка"))
    steps.append((rf"S_2 = \\text{{вторая наибольшая}} = {_fmt(S2)} В·А", "Вторая по величине междуфазная нагрузка"))
    steps.append((rf"S_\\varphi = {_fmt(S_phi)} В·А", "Нагрузка на фазное напряжение"))
    if S2 == 0:
        steps.append((rf"K = S_1/S_2 \\to \\infty  (S_2 = 0)", "Коэффициент К (вырожденный случай)"))
        steps.append((rf"S_{{н.ф}} = \\frac{{S_1}}{{\\sqrt{{3}}}} + S_\\varphi = "
                      rf"\\frac{{{_fmt(S1)}}}{{1.732}} + {_fmt(S_phi)} = {_fmt(S1/math.sqrt(3) + S_phi)} В·А",
                      "Формула (3), предел при S_2 = 0"))
        return steps, S1 / math.sqrt(3) + S_phi
    K = S1 / S2
    steps.append((rf"K = S_1 / S_2 = {_fmt(S1)} / {_fmt(S2)} = {_fmt(K)}", "Коэффициент К"))
    inner = 1 + K**2 + K
    steps.append((rf"1 + K^2 + K = 1 + {_fmt(K)}^2 + {_fmt(K)} = {_fmt(inner)}", "Под квадратный корень"))
    sqrt_val = math.sqrt(inner)
def calc_snf_delta_steps(S_ab, S_bc, S_ca):
    """
    Возвращает список шагов расчёта для открытого треугольника (РД стр. 109, стр. 117-118, Приложение 3).
    Каждый шаг: (formula_latex, description)

    По выражению (3) БЕЗ множителя 1/sqrt(3), т.к. каждый ТН работает на
    линейное напряжение 100 В:

        Sн.тн = S2 * sqrt(1 + K^2 + K) = sqrt(S1^2 + S2^2 + S1*S2),   K = S1 / S2

    где S1, S2 — две наибольшие междуфазные нагрузки.
    Нагрузку на напряжение Uca в открытом треугольнике по методу РД не включают
    (она распределяется между фазами ab, bc — см. РД стр. 109, Приложение 3;
     пример 4, стр. 117-118).
    """
    steps = []
    S1, S2 = _two_largest(S_ab, S_bc, S_ca)
    steps.append((rf"S_1 = \\max(S_{{ab}}, S_{{bc}}, S_{{ca}}) = {_fmt(S1)} В·А", "Наибольшая междуфазная нагрузка"))
    steps.append((rf"S_2 = \\text{{вторая наибольшая}} = {_fmt(S2)} В·А", "Вторая по величине междуфазная нагрузка"))
    if S1 == 0:
        steps.append((rf"S_{{н.тн}} = 0 В·А", "Нагрузка отсутствует"))
        return steps, 0.0
    if S2 == 0:
        steps.append((rf"K = 0  (S_2 = 0)", "Коэффициент К"))
        steps.append((rf"S_{{н.тн}} = S_1 = {_fmt(S1)} В·А", "Одна междуфазная нагрузка"))
        return steps, S1
    K = S1 / S2
    steps.append((rf"K = S_1 / S_2 = {_fmt(S1)} / {_fmt(S2)} = {_fmt(K)}", "Коэффициент К"))
    inner = 1 + K**2 + K
    steps.append((rf"1 + K^2 + K = 1 + {_fmt(K)}^2 + {_fmt(K)} = {_fmt(inner)}", "Под квадратный корень"))
    sqrt_val = math.sqrt(inner)
    snf = S2 * sqrt_val
    steps.append((rf"S_{{н.тн}} = S_2 \\times \\sqrt{{1 + K^2 + K}} = {_fmt(S2)} \\times {_fmt(sqrt_val)} = {_fmt(snf)} В·А",
                  "Итоговая нагрузка по выражению (3) РД стр. 109 (без 1/\\sqrt{{3}}, т.к. U_л = 100 В)"))
    return steps, snf

def calc_evaluate_steps(scheme, tn_type, S_ab, S_bc, S_ca, S_phi, S_nom):
    """
    Возвращает шаги для evaluate_winding с подстановкой.
    """
    steps = []
    if scheme == "star":
        star_steps, S_nf = calc_snf_star_steps(S_ab, S_bc, S_ca, S_phi)
        steps.extend(star_steps)
        if tn_type == "3phase":
            total = 3 * S_nf
            steps.append((rf"S_{{проверка}} = 3 \\times S_{{н.ф}} = 3 \\times {_fmt(S_nf)} = {_fmt(total)} В·А",
                          "Утроенная мощность наиболее загруженной фазы (РД стр. 15, п. 3.2.3)"))
            steps.append((rf"S_{{ном}} = {_fmt(S_nom)} В·А", "Номинал ТН (суммарный)"))
            is_over = total > S_nom
            cmp = ">" if is_over else "\\le"
            steps.append((rf"{_fmt(total)} {cmp} {_fmt(S_nom)}", "Сравнение с номиналом"))
            return steps, S_nf, total, is_over, f"3·Sн.ф = {total:.2f} В·А"
        else:
            total = S_nf
            steps.append((rf"S_{{проверка}} = S_{{н.ф}} = {_fmt(total)} В·А",
                          "Сравнение с мощностью одной фазы (группа 3 однофазных)"))
            steps.append((rf"S_{{ном}} = {_fmt(S_nom)} В·А", "Номинал одной фазы"))
            is_over = total > S_nom
            cmp = ">" if is_over else "\\le"
            steps.append((rf"{_fmt(total)} {cmp} {_fmt(S_nom)}", "Сравнение с номиналом"))
            return steps, S_nf, total, is_over, f"Sн.ф = {total:.2f} В·А"
    else:
        delta_steps, S_nf = calc_snf_delta_steps(S_ab, S_bc, S_ca)
        steps.extend(delta_steps)
        total = S_nf
        steps.append((rf"S_{{проверка}} = S_{{н.тн}} = {_fmt(total)} В·А", "Нагрузка на наиболее загруженный ТН"))
        steps.append((rf"S_{{ном}} = {_fmt(S_nom)} В·А", "Номинал одного ТН"))
        is_over = total > S_nom
        cmp = ">" if is_over else "\\le"
        steps.append((rf"{_fmt(total)} {cmp} {_fmt(S_nom)}", "Сравнение с номиналом"))
        return steps, S_nf, total, is_over, f"Sн.тн = {total:.2f} В·А"

def calculate_snf_star(S_ab, S_bc, S_ca, S_phi=0.0):
    """РД ф. (3): нагрузка наиболее загруженной фазы для звезды.

    Sн.ф = (S2 / sqrt(3)) * sqrt(1 + K^2 + K) + S_phi, где K = S1/S2,
    S1, S2 — две наибольшие междуфазные нагрузки (См. РД стр. 15, Приложение 3).

    Множитель 1/sqrt(3) обязателен, т.к. формула выводится из фазного напряжения
    Uф = Uл / sqrt(3) = 100 / sqrt(3) В (РД стр. 15, Приложение 3;
    пример 3, стр. 116: Sab=303, Sbc=324,39, Sca=480 => Sн.ф = 407 В·А).

    Когда только одна междуфазная нагрузка (S2 == 0), по пределу ф. (3)
    Sн.ф = S1 / sqrt(3) + S_phi.
    """
    S1, S2 = _two_largest(S_ab, S_bc, S_ca)
    if S2 == 0:
        return S1 / math.sqrt(3) + S_phi
    K = S1 / S2
    return S2 * math.sqrt(1 + K**2 + K) / math.sqrt(3) + S_phi

def calculate_snf_delta(S_ab, S_bc, S_ca):
    """РД стр. 109: нагрузка на наиболее загруженный ТН открытого треугольника.
    По выражению (3) БЕЗ множителя 1/sqrt(3), т.к. каждый ТН работает на
    линейное напряжение 100 В.

    S1, S2 — две наибольшие междуфазные нагрузки (РД стр. 109, Приложение 3;
    пример 4, стр. 117-118: Sab=Sbc=36 => Sн.тн = 62 В·А;
                          Sag=13.25, Sbc=10 => Sн.тн = 20.2 В·А).

    Snf = sqrt(S1^2 + S2^2 + S1*S2)  (эквивалентно S2*sqrt(1+K^2+K), K=S1/S2)
    """
    S1, S2 = _two_largest(S_ab, S_bc, S_ca)
    if S1 == 0:
        return 0.0
    if S2 == 0:
        return S1
    K = S1 / S2
    return S2 * math.sqrt(1 + K**2 + K)

def evaluate_winding(scheme, tn_type, S_ab, S_bc, S_ca, S_phi, S_nom):
    """
    Возвращает (S_nf, total_load, is_overload, hint).
    tn_type: '3phase' | '3single' | '2single_delta'
    """
    if scheme == "star":
        S_nf = calculate_snf_star(S_ab, S_bc, S_ca, S_phi)
        if tn_type == "3phase":
            total = 3 * S_nf
            hint = "3·S_нф (утроенная мощность наиболее загруженной фазы, сравнивается с Sном)"
        else:  # 3single
            total = S_nf
            hint = "S_нф (для группы 3 однофазных — с мощностью одной фазы)"
    else:  # delta
        S_nf = calculate_snf_delta(S_ab, S_bc, S_ca)
        total = S_nf
        hint = "S_нагр.тн (для 2 однофазных — с мощностью одного ТН)"
    return S_nf, total, total > S_nom, hint

def suggest_optimization(S_ab, S_bc, S_ca, S_phi, scheme, tn_type, rated_power):
    if scheme == "star":
        cur_total = (3 if tn_type == "3phase" else 1) * calculate_snf_star(S_ab, S_bc, S_ca, S_phi)
    else:
        cur_total = calculate_snf_delta(S_ab, S_bc, S_ca)
    if cur_total <= rated_power:
        return None

    loads = [S_ab, S_bc, S_ca]
    min_idx = loads.index(min(loads))
    new = list(loads)
    moved = new[min_idx]
    new[min_idx] = 0
    for j in range(3):
        if j != min_idx:
            new[j] += moved / 2

    if scheme == "star":
        new_total = (3 if tn_type == "3phase" else 1) * calculate_snf_star(new[0], new[1], new[2], S_phi)
    else:
        new_total = calculate_snf_delta(new[0], new[1], new[2])

    if new_total <= rated_power:
        return {"new_ab": new[0], "new_bc": new[1], "new_ca": new[2], "new_total": new_total}
    return None
import math

# =====================================================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ДЛЯ ОТОБРАЖЕНИЯ ШАГОВ РАСЧЁТА (LaTeX)
# =====================================================================

def _fmt(v):
    """Форматирование числа для подстановки в формулу."""
    return f"{v:g}"

def calc_snf_star_steps(S_ab, S_bc, S_ca, S_phi=0.0):
    """
    Возвращает список шагов расчёта для звезды (См. РД стр. 15, ф. (3)).
    Каждый шаг: (formula_latex, description)
    """
    steps = []
    loads = sorted([S_ab, S_bc, S_ca], reverse=True)
    S1, S2 = loads[0], loads[1]
    steps.append((rf"S_1 = \max(S_{{ab}}, S_{{bc}}, S_{{ca}}) = {_fmt(S1)} В·А", "Наибольшая междуфазная нагрузка"))
    steps.append((rf"S_2 = \text{{вторая наибольшая}} = {_fmt(S2)} В·А", "Вторая по величине междуфазная нагрузка"))
    steps.append((rf"S_\varphi = {_fmt(S_phi)} В·А", "Нагрузка на фазное напряжение"))
    if S2 == 0:
        steps.append((rf"K = 0 \quad (S_2 = 0)", "Коэффициент К"))
        steps.append((rf"S_{{н.ф}} = S_1 + S_\varphi = {_fmt(S1)} + {_fmt(S_phi)} = {_fmt(S1 + S_phi)} В·А", "Формула (3), вырожденный случай"))
        return steps, S1 + S_phi
    K = S1 / S2
    steps.append((rf"K = S_1 / S_2 = {_fmt(S1)} / {_fmt(S2)} = {_fmt(K)}", "Коэффициент К"))
    inner = 1 + K**2 + K
    steps.append((rf"1 + K^2 + K = 1 + {_fmt(K)}^2 + {_fmt(K)} = {_fmt(inner)}", "Под квадратный корень"))
    sqrt_val = math.sqrt(inner)
    steps.append((rf"\sqrt{{1 + K^2 + K}} = \sqrt{{{_fmt(inner)}}} = {_fmt(sqrt_val)}", "Квадратный корень"))
    snf = S2 * sqrt_val / math.sqrt(3) + S_phi
    steps.append((rf"S_{{н.ф}} = \frac{{S_2}}{{\sqrt{{3}}}} \times \sqrt{{1 + K^2 + K}} + S_\varphi = "
                  rf"\frac{{{_fmt(S2)}}}{{1.732}} \times {_fmt(sqrt_val)} + {_fmt(S_phi)} = {_fmt(snf)} В·А",
                  "Итоговая нагрузка по ф. (3) РД стр. 15"))
    return steps, snf

def calc_snf_delta_steps(S_ab, S_bc, S_ca):
    """
    Возвращает список шагов расчёта для открытого треугольника (РД стр. 109).
    """
    steps = []
    S1 = max(S_ab, S_bc)
    if S1 == 0:
        steps.append((rf"S_1 = \max(S_{{ab}}, S_{{bc}}) = 0", "Нагрузка на более загруженный ТН"))
        steps.append((rf"S_{{н.тн}} = S_{{ca}} = {_fmt(S_ca)} В·А", "Только перекрёстная нагрузка"))
        return steps, S_ca
    if S_ca > 0:
        S2 = S_ca
        src = "S_ca (перекрёстная)"
    else:
        S2 = min(S_ab, S_bc)
        src = r"\min(S_{{ab}}, S_{{bc}})"
    steps.append((rf"S_1 = \max(S_{{ab}}, S_{{bc}}) = \max({_fmt(S_ab)}, {_fmt(S_bc)}) = {_fmt(S1)} В·А", "Нагрузка на более загруженный ТН"))
    steps.append((rf"S_2 = {src} = {_fmt(S2)} В·А", "Вторая нагрузка"))
    K = S2 / S1
    steps.append((rf"K = S_2 / S_1 = {_fmt(S2)} / {_fmt(S1)} = {_fmt(K)}", "Коэффициент К"))
    inner = 1 + K**2 + K
    steps.append((rf"1 + K^2 + K = 1 + {_fmt(K)}^2 + {_fmt(K)} = {_fmt(inner)}", "Под квадратный корень"))
    sqrt_val = math.sqrt(inner)
    steps.append((rf"\sqrt{{1 + K^2 + K}} = \sqrt{{{_fmt(inner)}}} = {_fmt(sqrt_val)}", "Квадратный корень"))
    snf = S1 * sqrt_val
    steps.append((rf"S_{{н.тн}} = S_1 \times \sqrt{{1 + K^2 + K}} = {_fmt(S1)} \times {_fmt(sqrt_val)} = {_fmt(snf)} В·А",
                  "Итоговая нагрузка по выражению (3) РД стр. 109 (без 1/√3, т.к. U_л = 100 В)"))
    return steps, snf

def calc_evaluate_steps(scheme, tn_type, S_ab, S_bc, S_ca, S_phi, S_nom):
    """
    Возвращает шаги для evaluate_winding с подстановкой.
    """
    steps = []
    if scheme == "star":
        star_steps, S_nf = calc_snf_star_steps(S_ab, S_bc, S_ca, S_phi)
        steps.extend(star_steps)
        if tn_type == "3phase":
            total = 3 * S_nf
            steps.append((rf"S_{{проверка}} = 3 \times S_{{н.ф}} = 3 \times {_fmt(S_nf)} = {_fmt(total)} В·А",
                          "Утроенная мощность наиболее загруженной фазы (РД стр. 15)"))
            steps.append((rf"S_{{ном}} = {_fmt(S_nom)} В·А", "Номинал ТН (суммарный)"))
            is_over = total > S_nom
            cmp = ">" if is_over else "≤"
            steps.append((rf"{_fmt(total)} {cmp} {_fmt(S_nom)}", "Сравнение с номиналом"))
            return steps, S_nf, total, is_over, f"3·Sн.ф = {total:.2f} В·А"
        else:
            total = S_nf
            steps.append((rf"S_{{проверка}} = S_{{н.ф}} = {_fmt(total)} В·А",
                          "Сравнение с мощностью одной фазы (группа 3 однофазных)"))
            steps.append((rf"S_{{ном}} = {_fmt(S_nom)} В·А", "Номинал одной фазы"))
            is_over = total > S_nom
            cmp = ">" if is_over else "≤"
            steps.append((rf"{_fmt(total)} {cmp} {_fmt(S_nom)}", "Сравнение с номиналом"))
            return steps, S_nf, total, is_over, f"Sн.ф = {total:.2f} В·А"
    else:
        delta_steps, S_nf = calc_snf_delta_steps(S_ab, S_bc, S_ca)
        steps.extend(delta_steps)
        total = S_nf
        steps.append((rf"S_{{проверка}} = S_{{н.тн}} = {_fmt(total)} В·А", "Нагрузка на наиболее загруженный ТН"))
        steps.append((rf"S_{{ном}} = {_fmt(S_nom)} В·А", "Номинал одного ТН"))
        is_over = total > S_nom
        cmp = ">" if is_over else "≤"
        steps.append((rf"{_fmt(total)} {cmp} {_fmt(S_nom)}", "Сравнение с номиналом"))
        return steps, S_nf, total, is_over, f"Sн.тн = {total:.2f} В·А"

def calculate_snf_star(S_ab, S_bc, S_ca, S_phi=0.0):
    """РД ф. (3): нагрузка наиболее загруженной фазы для звезды.

    Sн.ф = (S2 / sqrt(3)) * sqrt(1 + K^2 + K) + S_phi, где K = S1/S2,
    S1, S2 — две наибольшие междуфазные нагрузки (См. РД стр. 15, Приложение 3).

    Множитель 1/sqrt(3) обязателен, т.к. формула выводится из фазного напряжения
    Uф = Uл / sqrt(3) = 100 / sqrt(3) В (РД стр. 15, Приложение 3).

    Когда только одна междуфазная нагрузка (S2 == 0), К = 0,
    и по формуле (3) Sн.ф = S1 (РД стр. 117, пример 4, часть 1).
    """
    loads = sorted([S_ab, S_bc, S_ca], reverse=True)
    S1, S2 = loads[0], loads[1]
    if S2 == 0:
        return S1 + S_phi
    K = S1 / S2
    return S2 * math.sqrt(1 + K**2 + K) / math.sqrt(3) + S_phi

def calculate_snf_delta(S_ab, S_bc, S_ca):
    """
    РД стр. 109: нагрузка на наиболее загруженный ТН открытого треугольника.
    По выражению (3) БЕЗ множителя 1/sqrt(3), т.к. каждый ТН работает на
    линейное напряжение 100 В.

    S1 = max(Sab, Sbc) — нагрузка на более загруженный ТН.
    S2 = Sca если Sca > 0 (перекрёстная нагрузка), иначе min(Sab, Sbc)
         (когда перекрёстной нет, берётся второй ТН).
    Snf = sqrt(S1^2 + S2^2 + S1*S2)  (эквивалентно S1*sqrt(1+K^2+K), K=S2/S1)
    """
    S1 = max(S_ab, S_bc)
    if S1 == 0:
        return S_ca
    if S_ca > 0:
        S2 = S_ca
    else:
        S2 = min(S_ab, S_bc)
    K = S2 / S1
    return S1 * math.sqrt(1 + K**2 + K)

def evaluate_winding(scheme, tn_type, S_ab, S_bc, S_ca, S_phi, S_nom):
    """
    Возвращает (S_nf, total_load, is_overload, hint).
    tn_type: '3phase' | '3single' | '2single_delta'
    """
    if scheme == "star":
        S_nf = calculate_snf_star(S_ab, S_bc, S_ca, S_phi)
        if tn_type == "3phase":
            total = 3 * S_nf
            hint = "3·S_нф (утроенная мощность наиболее загруженной фазы, сравнивается с Sном)"
        else:  # 3single
            total = S_nf
            hint = "S_нф (для группы 3 однофазных — с мощностью одной фазы)"
    else:  # delta
        S_nf = calculate_snf_delta(S_ab, S_bc, S_ca)
        total = S_nf
        hint = "S_нагр.тн (для 2 однофазных — с мощностью одного ТН)"
    return S_nf, total, total > S_nom, hint

def suggest_optimization(S_ab, S_bc, S_ca, S_phi, scheme, tn_type, rated_power):
    if scheme == "star":
        cur_total = (3 if tn_type == "3phase" else 1) * calculate_snf_star(S_ab, S_bc, S_ca, S_phi)
    else:
        cur_total = calculate_snf_delta(S_ab, S_bc, S_ca)
    if cur_total <= rated_power:
        return None

    loads = [S_ab, S_bc, S_ca]
    min_idx = loads.index(min(loads))
    new = list(loads)
    moved = new[min_idx]
    new[min_idx] = 0
    for j in range(3):
        if j != min_idx:
            new[j] += moved / 2

    if scheme == "star":
        new_total = (3 if tn_type == "3phase" else 1) * calculate_snf_star(new[0], new[1], new[2], S_phi)
    else:
        new_total = calculate_snf_delta(new[0], new[1], new[2])

    if new_total <= rated_power:
        return {"new_ab": new[0], "new_bc": new[1], "new_ca": new[2], "new_total": new_total}
    return None
import math

def calculate_snf_star(S_ab, S_bc, S_ca, S_phi=0.0):
    """РД ф. (3): нагрузка наиболее загруженной фазы для звезды.

    Sн.ф = (S2 / sqrt(3)) * sqrt(1 + K^2 + K) + S_phi, где K = S1/S2,
    S1, S2 — две наибольшие междуфазные нагрузки (См. РД стр. 15, Приложение 3).

    Множитель 1/sqrt(3) обязателен, т.к. формула выводится из фазного напряжения
    Uф = Uл / sqrt(3) = 100 / sqrt(3) В (РД стр. 15, Приложение 3).

    Когда только одна междуфазная нагрузка (S2 == 0), К = 0,
    и по формуле (3) Sн.ф = S1 (РД стр. 117, пример 4, часть 1).
    """
    loads = sorted([S_ab, S_bc, S_ca], reverse=True)
    S1, S2 = loads[0], loads[1]
    if S2 == 0:
        return S1 + S_phi
    K = S1 / S2
    return S2 * math.sqrt(1 + K**2 + K) / math.sqrt(3) + S_phi

def calculate_snf_delta(S_ab, S_bc, S_ca):
    """
    РД стр. 109: нагрузка на наиболее загруженный ТН открытого треугольника.
    По выражению (3) БЕЗ множителя 1/sqrt(3), т.к. каждый ТН работает на
    линейное напряжение 100 В.

    S1 = max(Sab, Sbc) — нагрузка на более загруженный ТН.
    S2 = Sca если Sca > 0 (перекрёстная нагрузка), иначе min(Sab, Sbc)
         (когда перекрёстной нет, берётся второй ТН).
    Snf = sqrt(S1^2 + S2^2 + S1*S2)  (эквивалентно S1*sqrt(1+K^2+K), K=S2/S1)
    """
    S1 = max(S_ab, S_bc)
    if S1 == 0:
        return S_ca
    if S_ca > 0:
        S2 = S_ca
    else:
        S2 = min(S_ab, S_bc)
    K = S2 / S1
    return S1 * math.sqrt(1 + K**2 + K)

def evaluate_winding(scheme, tn_type, S_ab, S_bc, S_ca, S_phi, S_nom):
    """
    Возвращает (S_nf, total_load, is_overload, hint).
    tn_type: '3phase' | '3single' | '2single_delta'
    """
    if scheme == "star":
        S_nf = calculate_snf_star(S_ab, S_bc, S_ca, S_phi)
        if tn_type == "3phase":
            total = 3 * S_nf
            hint = "3·S_нф (утроенная мощность наиболее загруженной фазы, сравнивается с Sном)"
        else:  # 3single
            total = S_nf
            hint = "S_нф (для группы 3 однофазных — с мощностью одной фазы)"
    else:  # delta
        S_nf = calculate_snf_delta(S_ab, S_bc, S_ca)
        total = S_nf
        hint = "S_нагр.тн (для 2 однофазных — с мощностью одного ТН)"
    return S_nf, total, total > S_nom, hint

def suggest_optimization(S_ab, S_bc, S_ca, S_phi, scheme, tn_type, rated_power):
    if scheme == "star":
        cur_total = (3 if tn_type == "3phase" else 1) * calculate_snf_star(S_ab, S_bc, S_ca, S_phi)
    else:
        cur_total = calculate_snf_delta(S_ab, S_bc, S_ca)
    if cur_total <= rated_power:
        return None

    loads = [S_ab, S_bc, S_ca]
    min_idx = loads.index(min(loads))
    new = list(loads)
    moved = new[min_idx]
    new[min_idx] = 0
    for j in range(3):
        if j != min_idx:
            new[j] += moved / 2

    if scheme == "star":
        new_total = (3 if tn_type == "3phase" else 1) * calculate_snf_star(new[0], new[1], new[2], S_phi)
    else:
        new_total = calculate_snf_delta(new[0], new[1], new[2])

    if new_total <= rated_power:
        return {"new_ab": new[0], "new_bc": new[1], "new_ca": new[2], "new_total": new_total}
    return None
import math

def calculate_snf_star(S_ab, S_bc, S_ca, S_phi=0.0):
    """РД ф. (3): нагрузка наиболее загруженной фазы для звезды.

    Sн.ф = (S2 / sqrt(3)) * sqrt(1 + K^2 + K) + S_phi, где K = S1/S2,
    S1, S2 — две наибольшие междуфазные нагрузки (См. РД стр. 15, Приложение 3).

    Множитель 1/sqrt(3) обязателен, т.к. формула выводится из фазного напряжения
    Uф = Uл / sqrt(3) = 100 / sqrt(3) В (РД стр. 15, Приложение 3).

    Когда только одна междуфазная нагрузка (S2 == 0), К = 0,
    и по формуле (3) Sн.ф = S1 (РД стр. 117, пример 4, часть 1).
    """
    loads = sorted([S_ab, S_bc, S_ca], reverse=True)
    S1, S2 = loads[0], loads[1]
    if S2 == 0:
        return S1 + S_phi
    K = S1 / S2
    return S2 * math.sqrt(1 + K**2 + K) / math.sqrt(3) + S_phi

def calculate_snf_delta(S_ab, S_bc, S_ca):
    """
    РД стр. 109: нагрузка на каждый ТН открытого треугольника.
    По выражению (3) БЕЗ множителя 1/sqrt(3), т.к. каждый ТН работает на
    линейное напряжение 100 В (а не фазное 100/sqrt(3) В):
    S_нагр.тн = S_2 * sqrt(K^2 + K + 1), K = S_ca/S_2, S_2 = max(S_ab, S_bc).
    Здесь S_1 = S_ca (нагрузка на разъединённой вершине), S_2 = max(S_ab, S_bc).
    """
    S2 = max(S_ab, S_bc)
    if S2 == 0:
        return S_ca  # только перекрёстная нагрузка
    K = S_ca / S2
    return S2 * math.sqrt(K**2 + K + 1)

def evaluate_winding(scheme, tn_type, S_ab, S_bc, S_ca, S_phi, S_nom):
    """
    Возвращает (S_nf, total_load, is_overload, hint).
    tn_type: '3phase' | '3single' | '2single_delta'
    """
    if scheme == "star":
        S_nf = calculate_snf_star(S_ab, S_bc, S_ca, S_phi)
        if tn_type == "3phase":
            total = 3 * S_nf
            hint = "3·S_нф (утроенная мощность наиболее загруженной фазы, сравнивается с Sном)"
        else:  # 3single
            total = S_nf
            hint = "S_нф (для группы 3 однофазных — с мощностью одной фазы)"
    else:  # delta
        S_nf = calculate_snf_delta(S_ab, S_bc, S_ca)
        total = S_nf
        hint = "S_нагр.тн (для 2 однофазных — с мощностью одного ТН)"
    return S_nf, total, total > S_nom, hint

def suggest_optimization(S_ab, S_bc, S_ca, S_phi, scheme, tn_type, rated_power):
    if scheme == "star":
        cur_total = (3 if tn_type == "3phase" else 1) * calculate_snf_star(S_ab, S_bc, S_ca, S_phi)
    else:
        cur_total = calculate_snf_delta(S_ab, S_bc, S_ca)
    if cur_total <= rated_power:
        return None

    loads = [S_ab, S_bc, S_ca]
    min_idx = loads.index(min(loads))
    new = list(loads)
    moved = new[min_idx]
    new[min_idx] = 0
    for j in range(3):
        if j != min_idx:
            new[j] += moved / 2

    if scheme == "star":
        new_total = (3 if tn_type == "3phase" else 1) * calculate_snf_star(new[0], new[1], new[2], S_phi)
    else:
        new_total = calculate_snf_delta(new[0], new[1], new[2])

    if new_total <= rated_power:
        return {"new_ab": new[0], "new_bc": new[1], "new_ca": new[2], "new_total": new_total}
    return None
import math

def calculate_snf_star(S_ab, S_bc, S_ca, S_phi=0.0):
    """РД ф. (3): нагрузка наиболее загруженной фазы для звезды.

    Sн.ф = S2 * sqrt(1 + K^2 + K) + S_phi, где K = S1/S2,
    S1, S2 — две наибольшие междуфазные нагрузки (См. РД стр. 15, Приложение 3).

    Когда только одна междуфазная нагрузка (S2 == 0), К = 0,
    и по формуле (3) Sн.ф = S1 (РД стр. 117, пример 4, часть 1).
    """
    loads = sorted([S_ab, S_bc, S_ca], reverse=True)
    S1, S2 = loads[0], loads[1]
    if S2 == 0:
        return S1 + S_phi
    K = S1 / S2
    return S2 * math.sqrt(1 + K**2 + K) + S_phi

def calculate_snf_delta(S_ab, S_bc, S_ca):
    """
    РД стр. 109: нагрузка на каждый ТН открытого треугольника.
    S_нагр.тн = S_2·√(K²+K+1), K = S_ca/S_2, S_2 = max(S_ab, S_bc).
    """
    S2 = max(S_ab, S_bc)
    if S2 == 0:
        return S_ca  # только перекрёстная
    K = S_ca / S2
    return S2 * math.sqrt(K**2 + K + 1)

def evaluate_winding(scheme, tn_type, S_ab, S_bc, S_ca, S_phi, S_nom):
    """
    Возвращает (S_nf, total_load, is_overload, hint).
    tn_type: '3phase' | '3single' | '2single_delta'
    """
    if scheme == "star":
        S_nf = calculate_snf_star(S_ab, S_bc, S_ca, S_phi)
        if tn_type == "3phase":
            total = 3 * S_nf
            hint = "3·S_нф (утроенная мощность наиболее загруженной фазы, сравнивается с Sном)"
        else:  # 3single
            total = S_nf
            hint = "S_нф (для группы 3 однофазных — с мощностью одной фазы)"
    else:  # delta
        S_nf = calculate_snf_delta(S_ab, S_bc, S_ca)
        total = S_nf
        hint = "S_нагр.тн (для 2 однофазных — с мощностью одного ТН)"
    return S_nf, total, total > S_nom, hint

def suggest_optimization(S_ab, S_bc, S_ca, S_phi, scheme, tn_type, rated_power):
    if scheme == "star":
        cur_total = (3 if tn_type == "3phase" else 1) * calculate_snf_star(S_ab, S_bc, S_ca, S_phi)
    else:
        cur_total = calculate_snf_delta(S_ab, S_bc, S_ca)
    if cur_total <= rated_power:
        return None

    loads = [S_ab, S_bc, S_ca]
    min_idx = loads.index(min(loads))
    new = list(loads)
    moved = new[min_idx]
    new[min_idx] = 0
    for j in range(3):
        if j != min_idx:
            new[j] += moved / 2

    if scheme == "star":
        new_total = (3 if tn_type == "3phase" else 1) * calculate_snf_star(new[0], new[1], new[2], S_phi)
    else:
        new_total = calculate_snf_delta(new[0], new[1], new[2])

    if new_total <= rated_power:
        return {"new_ab": new[0], "new_bc": new[1], "new_ca": new[2], "new_total": new_total}
    return None
