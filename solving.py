from decimal import Decimal


def norm_miss(days, norm):  # дни - вход
    return Decimal(days) * Decimal(norm) * Decimal(24)


def qprom(norm_miss_res, Q):  # Q - вводить
    return Decimal(norm_miss_res) + Decimal(Q)


def qsum(qprom, tarif_heat):  # ввод тарифа
    return Decimal(qprom) * Decimal(tarif_heat)


def mGVS(m1m2, tarif_hot_water): # ввод m1m2 и тарифа
    return Decimal(m1m2) * Decimal(1.0227) * Decimal(tarif_hot_water)


def res_sum(qsum, mGVS):
    return Decimal(qsum) + Decimal(mGVS)
