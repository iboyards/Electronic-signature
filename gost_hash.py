"""
Модуль: хэш-функция ГОСТ Р 34.11-2012 (Стрибог).
Вариант (256 или 512 бит) выбирается автоматически по размеру q:
  если 2^254 < q < 2^256 — используется streebog256,
  если 2^508 < q < 2^512 — используется streebog512.
Использование готовой реализации хэш-функции допускается условием задания.
"""
import gostcrypto


def _algo(q: int) -> str:
    """Выбор варианта Стрибога по размеру q (раздел 5.2 ГОСТ Р 34.10-2012)."""
    return 'streebog256' if q.bit_length() <= 256 else 'streebog512'


def hash_file(path: str, q: int) -> bytes:
    """Вычисляет хэш файла по ГОСТ Р 34.11-2012."""
    h = gostcrypto.gosthash.new(_algo(q))
    with open(path, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.digest()
