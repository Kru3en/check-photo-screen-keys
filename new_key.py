#!/usr/bin/env python3
"""Выпуск ключа для check-photo-screen.

Печатает новый ключ и дописывает строку о нём в keys.txt. В файл попадает не сам
ключ, а его отпечаток (SHA-256), дата создания и дата окончания — по отпечатку
ключ не восстановить, поэтому keys.txt можно держать в открытом репозитории.

Примеры:
    python3 new_key.py --days 30 --note "Вася"
    python3 new_key.py --until "2026-12-31 23:59" --note "Петя"
    python3 new_key.py --hours 2

Время — по часам этого компьютера, с его часовым поясом.
После запуска отправьте keys.txt на GitHub (git add / commit / push).
"""
import argparse
import hashlib
import secrets
from datetime import datetime, timedelta

ALPHABET = "ABCDEFGHJKMNPQRSTVWXYZ23456789"  # без похожих друг на друга I, L, O, U, 0, 1
STAMP = "%Y-%m-%d %H:%M"


def stamp(moment):
    zone = moment.strftime("%z")  # +0300
    return f"{moment.strftime(STAMP)} {zone[:3]}:{zone[3:]}"


def main():
    args = argparse.ArgumentParser(description="Выпустить ключ для check-photo-screen")
    args.add_argument("--days", type=float, help="сколько дней действует ключ")
    args.add_argument("--hours", type=float, help="сколько часов действует ключ")
    args.add_argument("--until", help='действует до: "ГГГГ-ММ-ДД ЧЧ:ММ" по местному времени')
    args.add_argument("--note", default="", help="заметка: кому выдан ключ")
    args.add_argument("--file", default="keys.txt", help="файл со списком ключей (по умолчанию keys.txt)")
    opts = args.parse_args()

    created = datetime.now().astimezone().replace(second=0, microsecond=0)
    if opts.until:
        expires = datetime.strptime(opts.until, STAMP).replace(tzinfo=created.tzinfo)
    elif opts.days or opts.hours:
        expires = created + timedelta(days=opts.days or 0, hours=opts.hours or 0)
    else:
        args.error("укажите срок: --days, --hours или --until")
    if expires <= created:
        args.error("дата окончания уже прошла")
    if "|" in opts.note:
        args.error("в заметке нельзя использовать знак |")

    letters = "".join(secrets.choice(ALPHABET) for _ in range(20))
    key = "-".join(letters[i:i + 5] for i in range(0, 20, 5))
    # Программа сверяет ключ без дефисов и заглавными буквами.
    fingerprint = hashlib.sha256(letters.encode()).hexdigest()

    try:
        with open(opts.file, encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        text = "# Ключи check-photo-screen: отпечаток | создан | действует до | заметка\n"
    if text and not text.endswith("\n"):
        text += "\n"
    text += f"{fingerprint} | {stamp(created)} | {stamp(expires)} | {opts.note}\n"
    with open(opts.file, "w", encoding="utf-8") as f:
        f.write(text)

    print(f"Ключ:         {key}")
    print(f"Создан:       {stamp(created)}")
    print(f"Действует до: {stamp(expires)}")
    print(f"Строка добавлена в {opts.file}. Отправьте файл на GitHub, чтобы ключ заработал.")
    print("Ключ нигде не сохраняется — запишите его сейчас.")


if __name__ == "__main__":
    main()
