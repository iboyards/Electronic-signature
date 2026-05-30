"""
Модуль: арифметика эллиптической кривой и вспомогательные алгоритмы
ГОСТ Р 34.10-2012
"""


def extended_gcd(a, b):
    """
    Расширенный алгоритм Евклида.
    Возвращает (d, x, y) такие, что a*x + b*y = d = НОД(a, b).
    """
    x2, x1 = 1, 0
    y2, y1 = 0, 1
    while b > 0:
        q = a // b
        r = a - q * b
        x = x2 - q * x1
        y = y2 - q * y1
        a, b   = b, r
        x2, x1 = x1, x
        y2, y1 = y1, y
    return a, x2, y2


def mod_inverse(a, n):
    """
    Нахождение обратного элемента a^{-1} mod n
    через расширенный алгоритм Евклида.
    """
    d, _, y = extended_gcd(n, a)
    if d != 1:
        raise ValueError(f"Обратного не существует: НОД({a}, {n}) = {d}")
    return y % n


# Нулевая точка — нейтральный элемент группы точек кривой
INF = None


def ec_add(P, Q, a, p):
    """
    Сложение двух точек эллиптической кривой y^2 = x^3 + ax + b (mod p).
    Реализует формулы (4) и (5) из ГОСТ Р 34.10-2012, раздел 5.1.
    Точка задаётся как кортеж (x, y) или INF (нулевая точка).
    """
    if P is INF: return Q
    if Q is INF: return P

    x1, y1 = P
    x2, y2 = Q

    # Сумма взаимно обратных точек равна нулевой точке
    if x1 == x2 and (y1 + y2) % p == 0:
        return INF

    if x1 == x2 and y1 == y2:
        # Удвоение точки — формула (5)
        inv = mod_inverse(2 * y1 % p, p)
        lam = (3 * x1 * x1 + a) % p * inv % p
    else:
        # Сложение различных точек — формула (4)
        inv = mod_inverse((x2 - x1) % p, p)
        lam = (y2 - y1) % p * inv % p

    x3 = (lam * lam - x1 - x2) % p
    y3 = (lam * (x1 - x3) - y1) % p
    return (x3, y3)


def ec_mul(k, P, a, p):
    """
    Скалярное умножение точки: Q = k * P.
    Алгоритм удвоения и сложения (аналог быстрого возведения в степень).
    """
    if k == 0: return INF
    if k < 0:
        x, y = P
        return ec_mul(-k, (x, (-y) % p), a, p)

    result = INF
    addend = P
    while k:
        if k & 1:
            result = ec_add(result, addend, a, p)
        addend = ec_add(addend, addend, a, p)
        k >>= 1
    return result
