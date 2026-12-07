"""Відтворює модельний CSV для аналізу вибору місця практики.

Запуск: python3 моделювання_анкети.py
Файл lr9_відповіді_04.csv містить 100 штучних профілів. Опитаних людей — 0.

У дослідженні UGEN «Найкращий роботодавець 2026» (2 328 учасників)
81,8 % включили зарплату до п’яти основних чинників. У моделі 82 профілі
отримують важливість оплати 4 або 5 балів. Частки прихильників гібридної
роботи (74,1 %), віддаленої (19,3 %) й офісної (6,5 %) задають розміри
трьох груп — 74, 19 та 7 профілів.
https://www.ugen.agency/post/naikrashchyi-robotodavets-2026-reitynh-molodi

У дослідженні STUD-POINT за лютий 2025 року близько третини опитаних
розглядали лише добре оплачувані стажування. Тому для 33 профілів обрано
вищий поріг гідної оплати, а для 67 — нижчий. Конкретні пороги 20–30 та
5–15 тис. грн задає модель. Готовність погодитися на стажування та судження
про гідну оплату — різні запитання.
https://cases.media/article/yak-kompaniyam-zaluchiti-do-svoyeyi-roboti-ukrayinsku-molod-u-2026-roci

У дослідженні Cedos та Info Sapiens (Вінниця, 2023) 990 зайнятих жителів
відповіли, скільки хвилин готові витрачати на дорогу в один бік. Лише вдома,
3–10, 11–20, 21–30, 31–50, 51–60 та понад 60 хв вибрали відповідно
1, 5, 15, 34, 16, 25 та 5 %. Округлені частки у виданні дають 101 %.
Після нормування до 100 методом найбільших остач у групах 1, 5, 15, 33,
16, 25 та 5 профілів. Максимально прийнятна тривалість використана як
наближення до поняття «близько». Дослідження охопило зайнятих вінничан.
На сітці анкети перша група не обирає жодного рівня. Для решти задано межі
10, 20, 30, 40/50 (по 8 профілів), 60 та 60 хв. Остання межа відповідає
найбільшому часу в анкеті. Розподіл усередині інтервалів є припущенням.
У цьому ж дослідженні 1010 респондентів оцінювали важливість часу в дорозі
при виборі роботи (с. 23). Частки за балами 1, 2, 3, 4 та 5 — 13, 10, 21,
21 та 35 %. Ще 1 % не дали оцінки. Відповіді на шкалі після опублікованого
округлення вже дають 100 %, тому беремо їх як квоти для 100 профілів.
https://www.sapiens.com.ua/publications/socpol-research/302/komyutyng-u-vinnyczi-1.pdf#page=25

В опублікованих результатах наведено агрегати за іншими анкетами. Оцінки
за шкалами лабораторної, відповідність між форматом роботи й кількістю годин
удома, індивідуальні пороги та зв’язки між відповідями задає код нижче.
Для оплати та формату групи перемішуються незалежно. Число 100 вибрано
для зручності перерахунку відсотків. Воно не визначає точність опитування.
"""
import csv
import json
import math
import random
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
OUTPUT = FOLDER / "lr9_відповіді_04.csv"
VARIANTS = FOLDER / "дані" / "lr9_варіанти.json"
SEED = 904


def score_scenario(pay, commute, min_pay, max_commute, pay_importance,
                   commute_importance, baseline):
    """Шкала 0–10 для однієї комбінації оплати й часу в дорозі."""
    # Максимум за оплату — на рівні подвійного порога профілю.
    # Максимум за дорогу — при нульовому часі, нуль — при подвійному порозі.
    pay_score = min(pay / (2 * min_pay), 1)
    commute_score = int(commute == 0) if max_commute == 0 else max(1 - commute / (2 * max_commute), 0)
    weighted_score = (pay_importance * pay_score + commute_importance * commute_score
                      ) / (pay_importance + commute_importance)
    return min(10, max(0, math.floor(10 * weighted_score + baseline + 0.5)))


def make_profiles(choice):
    rng = random.Random(SEED)
    modes = ["гібрид"] * 74 + ["віддалено"] * 19 + ["офіс"] * 7
    higher_pay_threshold = [True] * 33 + [False] * 67
    high_pay_priority = [True] * 82 + [False] * 18
    for group in (modes, higher_pay_threshold, high_pay_priority):
        rng.shuffle(group)

    # Кожен зазначений елемент списку рівноймовірний. Повторення задають вагу.
    remote_min = {"гібрид": (8, 16, 16, 24), "віддалено": (24, 32, 40), "офіс": (0, 8)}
    remote_importance = {"гібрид": (3, 4, 5), "віддалено": (4, 5), "офіс": (1, 2, 3)}
    profiles = []
    for number, (mode, high_minimum, prioritize_pay) in enumerate(
            zip(modes, higher_pay_threshold, high_pay_priority), 1):
        limits = {
            "pay": rng.choice((20, 30) if high_minimum else (5, 10, 15)),
            "commute": rng.randrange(9),  # випадковий ранг для розподілу квот нижче
            "mentor": rng.choice((5, 6, 6, 7, 7, 8, 8, 9)),
            "remote": rng.choice(remote_min[mode]),
        }
        importance = {
            "pay": rng.choice((4, 5) if prioritize_pay else (2, 3)),
            "commute": rng.choice((2, 3, 3, 4, 4, 5)),
            "mentor": rng.choice((3, 4, 4, 5, 5)),
            "remote": rng.choice(remote_importance[mode]),
        }
        profiles.append((number, limits, importance, rng.uniform(-1, 1)))

    # Розподіляємо фіксовані квоти за випадковим рангом, нічиї вирішує
    # окрема перестановка, щоб не прив’язати тривалість дороги до номера рядка.
    ordered = profiles.copy()
    random.Random(f"{SEED}-commute").shuffle(ordered)
    ordered.sort(key=lambda profile: profile[1]["commute"])
    minute_limits = [0] + [10] * 5 + [20] * 15 + [30] * 33 + [40] * 8 + [50] * 8 + [60] * 30
    for (_, limits, _, _), minutes in zip(ordered, minute_limits, strict=True):
        limits["commute"] = minutes

    # Для другої квоти випадковий порядок вирівнюємо за початковою
    # важливістю. Перестановка визначає порядок усередині кожного бала.
    random.Random(f"{SEED}-importance").shuffle(ordered)
    ordered.sort(key=lambda profile: profile[2]["commute"])
    priorities = [1] * 13 + [2] * 10 + [3] * 21 + [4] * 21 + [5] * 35
    for (_, _, importance, _), priority in zip(ordered, priorities, strict=True):
        importance["commute"] = priority

    scenarios = choice["ситуації"]["значення"]
    for number, limits, importance, baseline in profiles:
        row = {"респондент": f"SIM{number:03d}"}
        for criterion in choice["критерії"]:
            key = criterion["ключ"]
            for level in criterion["рівні"]:
                if criterion["краще"] == "less":
                    accepted = level <= limits[key]
                else:
                    accepted = level >= limits[key]
                row[f"{key}={level}"] = int(accepted)
        for key, value in importance.items():
            row[f"важливість_{key}"] = value
        # Один особистий зсув для дев’яти умов зберігає їх послідовний порядок.
        for a, pay in enumerate(scenarios["pay"]):
            for b, commute in enumerate(scenarios["commute"]):
                row[f"оцінка_{a}_{b}"] = score_scenario(
                    pay, commute, limits["pay"], limits["commute"],
                    importance["pay"], importance["commute"], baseline)
        yield row


if __name__ == "__main__":
    choice = json.loads(VARIANTS.read_text(encoding="utf-8"))["4"]["вибір"]
    profiles = list(make_profiles(choice))
    with OUTPUT.open("w", newline="", encoding="utf-8-sig") as out:
        writer = csv.DictWriter(out, fieldnames=list(profiles[0]))
        writer.writeheader()
        writer.writerows(profiles)
