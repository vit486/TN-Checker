import math

BREAKER_MULTIPLIERS = {"B": 5, "C": 10, "D": 20, "Z": 3, "L": 5.5, "K": 14}

def calculate_zk(uk_percent, u_nom_v, s_nom_va):
    """Сопротивление КЗ ТН по РД стр. 121-122 (Приложение 3).

    Zк = Uк^2 / Sн, где Uк = uk% * Unom / 100
    => Zк = (uk%^2 * Unom^2) / (10000 * Sн)
    """
    return (uk_percent**2 * u_nom_v**2) / (10000 * s_nom_va)

def calculate_ikz(u_mf, zk, r_phase, r_zero=None, is_single_phase=False):
    """Расчёт тока КЗ по РД стр. 112-113 (Приложение 3).

    - Двухфазное КЗ (разомкнутый треугольник): Iкз = Uл / (2 * sqrt(Zk^2 + r_phase^2)), Uл = 100 В
    - Однофазное КЗ (звезда с нулём): Iкз = Uф / sqrt(Zk^2 + (r_phase + r_zero)^2), Uф = 100/√3 В
    """
    if r_zero is not None or is_single_phase:
        u_phase = 100.0 / math.sqrt(3)
        return u_phase / math.sqrt(zk**2 + (r_phase + (r_zero or 0.0))**2)
    return u_mf / (2 * math.sqrt(zk**2 + r_phase**2))

def get_trip_current(i_nom, breaker_type, characteristic=None):
    if breaker_type == "AP50":
        return 4 * i_nom
    return BREAKER_MULTIPLIERS.get(characteristic, 10) * i_nom

def sensitivity_for_all_chars(ikz_min, i_nom):
    return {c: ikz_min / (m * i_nom) for c, m in BREAKER_MULTIPLIERS.items()}
import math

BREAKER_MULTIPLIERS = {"B": 5, "C": 10, "D": 20, "Z": 3, "L": 5.5, "K": 14}

def calculate_zk(uk_percent, u_nom_v, s_nom_va):
    return (uk_percent * u_nom_v**2) / (100 * s_nom_va)

def calculate_ikz(u_mf, zk, r_phase, r_zero=None, is_single_phase=False):
    """Расчёт тока КЗ по РД стр. 112-113 (Приложение 3).

    - Двухфазное КЗ (разомкнутый треугольник): Iкз = Uл / (2 * sqrt(Zk^2 + r_phase^2)), Uл = 100 В
    - Однофазное КЗ (звезда с нулём): Iкз = Uф / sqrt(Zk^2 + (r_phase + r_zero)^2), Uф = 100/√3 В
    """
    if r_zero is not None or is_single_phase:
        u_phase = 100.0 / math.sqrt(3)
        return u_phase / math.sqrt(zk**2 + (r_phase + (r_zero or 0.0))**2)
    return u_mf / (2 * math.sqrt(zk**2 + r_phase**2))

def get_trip_current(i_nom, breaker_type, characteristic=None):
    if breaker_type == "AP50":
        return 4 * i_nom
    return BREAKER_MULTIPLIERS.get(characteristic, 10) * i_nom

def sensitivity_for_all_chars(ikz_min, i_nom):
    return {c: ikz_min / (m * i_nom) for c, m in BREAKER_MULTIPLIERS.items()}
