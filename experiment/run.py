"""Запуск: python experiment/run.py [N]. Результат — experiment/results.json.

Считает записи всех n <= N двумя способами и сверяет их. До 10^6 — около полуминуты,
контрольные точки не нужны: прерванный запуск повторяется целиком.
"""
import json
import math
import pathlib
import platform
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "src"))
from polite import count_by_definition, count_by_divisors, read_bfile   # noqa: E402

LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 6
EULER = 0.5772156649015329          # постоянная Эйлера

began = time.time()
total, odd = count_by_definition(LIMIT)
t_def = time.time() - began
divisors, small = count_by_divisors(LIMIT)
t_div = time.time() - began - t_def

# Т1 и Т3 на числах: оба способа дают одно и то же для каждого n
agree_total = all(total[n] == divisors[n] for n in range(1, LIMIT + 1))
agree_odd = all(odd[n] == small[n] for n in range(1, LIMIT + 1))

rows = []
power = 3
while 10 ** power <= LIMIT:
    top = 10 ** power
    impolite = [n for n in range(1, top + 1) if total[n] == 1]
    polite_odd = sum(odd[n] - 1 for n in range(1, top + 1))          # без однослагаемой записи
    polite_even = sum(total[n] - odd[n] for n in range(1, top + 1))
    mean = sum(total[n] for n in range(1, top + 1)) / top            # с однослагаемой, как у LeVeque
    leveque = 0.5 * math.log(top) + (2 * EULER + math.log(2) - 1) / 2
    rows.append({"N": top, "impolite": len(impolite),
                 "impolite_are_powers_of_two": impolite == [2 ** j for j in range(top.bit_length()) if 2 ** j <= top],
                 "polite_odd": polite_odd, "polite_even": polite_even,
                 "mean": mean, "leveque": leveque, "diff": mean - leveque,
                 "only_even": sum(1 for n in range(1, top + 1) if total[n] > 1 and odd[n] == 1)})
    power += 1

# наименьшее число с ровно r записями из двух и более слагаемых
least = {}
for n in range(1, LIMIT + 1):
    least.setdefault(total[n] - 1, n)
least = {r: least[r] for r in sorted(least)}
a038547 = read_bfile(ROOT / "data" / "b038547.txt")       # наименьшее с ровно m нечётными делителями
least_matches_oeis = all(a038547[r + 1] == n for r, n in least.items() if r + 1 in a038547)
# у каких r наименьшее число не попало в [1, N]: сравнить с OEIS
missing = [r for r in range(max(least) + 1) if r not in least]

# числа, у которых все записи из двух и более слагаемых чётной длины (Понг, с. 4)
only_even = [n for n in range(1, LIMIT + 1) if total[n] > 1 and odd[n] == 1]
only_even_one_record = all(total[n] == 2 for n in only_even)

RESULTS = HERE / "results.json"
RESULTS.write_text(json.dumps({
    "limit": LIMIT, "agree_total": agree_total, "agree_odd": agree_odd, "table": rows,
    "least": least, "least_matches_oeis": least_matches_oeis, "least_missing_r": missing,
    "only_even_first": only_even[:12], "only_even_one_record": only_even_one_record,
    "seconds_definition": round(t_def, 1), "seconds_divisors": round(t_div, 1),
    "python": platform.python_version()}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("результат:", RESULTS, f"({time.time() - began:.0f} с)")
