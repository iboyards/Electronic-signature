"""
Модуль: формирование и проверка ЭЦП по ГОСТ Р 34.10-2012.
Алгоритм I  — формирование подписи (раздел 6.1)
Алгоритм II — проверка подписи    (раздел 6.2)
"""
import random
from ec_math import ec_add, ec_mul, mod_inverse


def hash_to_int(h_bytes: bytes, q: int) -> int:
    alpha = int.from_bytes(h_bytes, byteorder='big')
    e = alpha % q
    return e if e != 0 else 1


def sign(h_bytes: bytes, d: int, params: dict, k: int = None) -> tuple:
    """Алгоритм I — формирование подписи."""
    p, a, q = params['p'], params['a'], params['q']
    P = (params['Px'], params['Py'])
    e = hash_to_int(h_bytes, q)
    while True:
        _k = k if k is not None else random.randint(1, q - 1)
        C = ec_mul(_k, P, a, p)
        if C is None:
            continue
        r = C[0] % q
        if r == 0:
            continue
        s = (r * d + _k * e) % q
        if s == 0:
            continue
        return (r, s)


def verify(h_bytes: bytes, r: int, s: int, Q_pub: tuple, params: dict) -> bool:
    """Алгоритм II — проверка подписи."""
    p, a, q = params['p'], params['a'], params['q']
    P = (params['Px'], params['Py'])
    if not (0 < r < q and 0 < s < q):
        return False
    e = hash_to_int(h_bytes, q)
    v  = mod_inverse(e, q)
    z1 = (s * v) % q
    z2 = (-r * v) % q
    C  = ec_add(ec_mul(z1, P, a, p), ec_mul(z2, Q_pub, a, p), a, p)
    if C is None:
        return False
    return C[0] % q == r
