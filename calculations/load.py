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
