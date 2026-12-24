from decimal import Decimal


def _to_dec(x) -> Decimal:
    if isinstance(x, Decimal):
        return x
    if isinstance(x, float):
        return Decimal(str(x))
    return Decimal(x)


def norm_miss(days, norm):
    return _to_dec(days) * _to_dec(norm) * Decimal("24")


def qprom(norm_miss_res, Q):
    return _to_dec(norm_miss_res) + _to_dec(Q)


def qsum(qprom_val, tarif_heat):
    return _to_dec(qprom_val) * _to_dec(tarif_heat)


def mGVS(m1m2, tarif_hot_water):
    return _to_dec(m1m2) * Decimal("1.0227") * _to_dec(tarif_hot_water)


def res_sum(qsum_val, mgvs_val):
    return _to_dec(qsum_val) + _to_dec(mgvs_val)