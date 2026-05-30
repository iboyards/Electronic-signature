"""
ГОСТ Р 34.10-2012 — утилита командной строки.

Использование:
  python main.py keygen  --params params.json [--privkey priv.key] [--pubkey pub.key]
  python main.py sign    --file <файл> --params params.json [--privkey priv.key] [--sigfile doc.sig]
  python main.py verify  --file <файл> --params params.json [--pubkey pub.key]  [--sigfile doc.sig]
"""

import argparse
import json
import os
import sys
import random

from gost_hash import hash_file
from gost_sign import sign, verify


def load_params(path: str) -> dict:
    with open(path) as f:
        raw = json.load(f)
    return {k: int(v, 16) for k, v in raw.items()}


def save_privkey(path, d):
    with open(path, 'w') as f:
        json.dump({'d': format(d, 'x')}, f, indent=2)
    print(f"[+] Закрытый ключ сохранён: {path}")

def load_privkey(path):
    with open(path) as f:
        return int(json.load(f)['d'], 16)

def save_pubkey(path, Qx, Qy):
    with open(path, 'w') as f:
        json.dump({'Qx': format(Qx, 'x'), 'Qy': format(Qy, 'x')}, f, indent=2)
    print(f"[+] Открытый ключ сохранён: {path}")

def load_pubkey(path):
    with open(path) as f:
        data = json.load(f)
    return (int(data['Qx'], 16), int(data['Qy'], 16))

def save_signature(path, r, s):
    with open(path, 'w') as f:
        json.dump({'r': format(r, 'x'), 's': format(s, 'x')}, f, indent=2)
    print(f"[+] Подпись сохранена: {path}")

def load_signature(path):
    with open(path) as f:
        data = json.load(f)
    return int(data['r'], 16), int(data['s'], 16)


def cmd_keygen(args):
    from ec_math import ec_mul
    params = load_params(args.params)
    print(f"[*] Генерация ключевой пары...")
    d = random.randint(1, params['q'] - 1)
    Q = ec_mul(d, (params['Px'], params['Py']), params['a'], params['p'])
    save_privkey(args.privkey, d)
    save_pubkey(args.pubkey, Q[0], Q[1])
    print("[+] Готово.")


def cmd_sign(args):
    for path, label in [(args.file, 'файл'), (args.privkey, 'закрытый ключ'), (args.params, 'параметры')]:
        if not os.path.exists(path):
            print(f"[-] Не найден {label}: {path}", file=sys.stderr); sys.exit(1)
    params = load_params(args.params)
    print(f"[*] Вычисление хэша файла: {args.file}")
    h = hash_file(args.file, params['q'])
    print(f"[*] Хэш (hex): {h.hex()}")
    d = load_privkey(args.privkey)
    print("[*] Формирование подписи...")
    r, s = sign(h, d, params)
    save_signature(args.sigfile, r, s)
    print("[+] Готово.")


def cmd_verify(args):
    for path in (args.file, args.pubkey, args.sigfile, args.params):
        if not os.path.exists(path):
            print(f"[-] Файл не найден: {path}", file=sys.stderr); sys.exit(1)
    params = load_params(args.params)
    print(f"[*] Вычисление хэша файла: {args.file}")
    h = hash_file(args.file, params['q'])
    print(f"[*] Хэш (hex): {h.hex()}")
    Q_pub = load_pubkey(args.pubkey)
    r, s  = load_signature(args.sigfile)
    print("[*] Проверка подписи...")
    ok = verify(h, r, s, Q_pub, params)
    if ok:
        print("[+] Подпись ВЕРНА.")
    else:
        print("[-] Подпись НЕВЕРНА или файл изменён!"); sys.exit(2)


def main():
    parser = argparse.ArgumentParser(
        description="ЭЦП по ГОСТ Р 34.10-2012",
        formatter_class=argparse.RawTextHelpFormatter
    )
    sub = parser.add_subparsers(dest='command', required=True)

    p_kg = sub.add_parser('keygen', help='Генерация ключевой пары')
    p_kg.add_argument('--params',  required=True,      help='Файл параметров кривой (JSON)')
    p_kg.add_argument('--privkey', default='priv.key', help='Файл закрытого ключа')
    p_kg.add_argument('--pubkey',  default='pub.key',  help='Файл открытого ключа')

    p_sg = sub.add_parser('sign', help='Подписать файл')
    p_sg.add_argument('--file',    required=True,      help='Подписываемый файл')
    p_sg.add_argument('--params',  required=True,      help='Файл параметров кривой (JSON)')
    p_sg.add_argument('--privkey', default='priv.key', help='Файл закрытого ключа')
    p_sg.add_argument('--sigfile', default='doc.sig',  help='Файл подписи')

    p_vr = sub.add_parser('verify', help='Проверить подпись файла')
    p_vr.add_argument('--file',    required=True,      help='Проверяемый файл')
    p_vr.add_argument('--params',  required=True,      help='Файл параметров кривой (JSON)')
    p_vr.add_argument('--pubkey',  default='pub.key',  help='Файл открытого ключа')
    p_vr.add_argument('--sigfile', default='doc.sig',  help='Файл подписи')

    args = parser.parse_args()
    {'keygen': cmd_keygen, 'sign': cmd_sign, 'verify': cmd_verify}[args.command](args)


if __name__ == '__main__':
    main()
