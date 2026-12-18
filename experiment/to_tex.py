"""Числа для статьи: experiment/results.json -> paper/results.tex (макросы LaTeX).

В тексте статьи нет ни одного числа из опыта, набранного руками: всё идёт отсюда. Слова «совпали» и «выполнено»
в статье опираются на проверки ниже: если хоть одна не прошла, программа падает и статья не собирается.
"""
import json
import math
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
R = json.loads((ROOT / "experiment" / "results.json").read_text(encoding="utf-8"))
TIMINGS = ROOT / "experiment" / "timings.json"
T = json.loads(TIMINGS.read_text(encoding="utf-8")) if TIMINGS.exists() else {}

# Проверки, на которые опирается текст статьи
for flag in ("agree_total", "agree_odd", "least_matches_oeis", "even_le_odd", "only_even_one_record",
             "only_even_is_pong_form", "pong_3pow_oeis_iff_prime"):
    assert R[flag], f"не выполнено: {flag}"
assert all(r["impolite_are_powers_of_two"] for r in R["table"]), "не выполнено: impolite_are_powers_of_two"
assert len(R["table"]) >= 3, "статье нужны N = 10^3 ... 10^5 и дальше: запустите run.py с N >= 100000"


def num(x):
    """Целое с тонкими пробелами по разрядам: 1\\,000\\,000."""
    return f"{x:,}".replace(",", "\\,")


def dec(x, digits):
    """Дробное с запятой: 0{,}4238."""
    return f"{x:.{digits}f}".replace(".", "{,}")


def dec_up(x, digits):
    """Верхняя оценка: округление вверх, 0,04216 -> 0{,}043."""
    return dec(math.ceil(x * 10 ** digits) / 10 ** digits, digits)


def sci(x):
    """Малое число в виде 1{,}33 \\cdot 10^{-3}."""
    m, e = f"{x:.2e}".split("e")
    return f"{m.replace('.', '{,}')} \\cdot 10^{{{int(e)}}}"


def power(n):
    """10^k для степеней десяти, иначе число."""
    k = len(str(n)) - 1
    return f"10^{{{k}}}" if n == 10 ** k else num(n)


def factor(n):
    """Разложение на простые для формулы: 3^{2} \\cdot 5."""
    parts, p = [], 2
    while p * p <= n:
        e = 0
        while n % p == 0:
            n //= p
            e += 1
        if e:
            parts.append(f"{p}^{{{e}}}" if e > 1 else str(p))
        p += 1
    if n > 1:
        parts.append(str(n))
    return " \\cdot ".join(parts)


def is_power_of_three(n):
    while n % 3 == 0:
        n //= 3
    return n == 1


def is_product_of_distinct_odd_primes(n):
    if n % 2 == 0 or n == 1:
        return False
    p = 3
    while p * p <= n:
        if n % p == 0:
            n //= p
            if n % p == 0:
                return False
        p += 2
    return True


def verdict(flag):
    return "принята" if flag else "отвергнута"


table = R["table"]
least = {int(r): n for r, n in R["least"].items()}
delta = [(r["polite_odd"] - r["polite_even"]) / (r["polite_odd"] + r["polite_even"]) for r in table]
means = [r["mean"] for r in table]
steps = [means[i + 1] - means[i] for i in range(len(means) - 1)]
first, top = table[0], table[-1]

# Гипотезы автора — по правилам, записанным в research/problem.md до первого запуска
kinds = [least[r] for r in (2, 3, 4)]
g1 = any(map(is_power_of_three, kinds)) and any(map(is_product_of_distinct_odd_primes, kinds))
g2a = abs(delta[-1]) < 0.1
g2b = all(abs(delta[i + 1]) < abs(delta[i]) for i in range(len(delta) - 1))
g3a = steps[-1] < steps[0] / 2
g3b = max(steps) / min(steps) < 1.2
# Критерий верности: отличие от LeVeque убывает с ростом N; и более слабая оценка
absdiff = [abs(r["diff"]) for r in table]
leveque_monotone = all(absdiff[i + 1] < absdiff[i] for i in range(len(absdiff) - 1))
scaled = max(abs(r["diff"]) * math.sqrt(r["N"]) for r in table)
pong_fail_s = R["pong_3pow_fails_own"][0]
pong_fail = next(row for row in R["pong_3pow_own"] if row["s"] == pong_fail_s)

macros = {
    "PythonVersion": R["python"],
    "LimitN": f"${power(R['limit'])}$",
    "SecDef": dec(T["seconds_definition"], 1) if T else "?",
    "SecDiv": dec(T["seconds_divisors"], 1) if T else "?",
    "LeastTwo": num(least[2]), "LeastThree": num(least[3]), "LeastFour": num(least[4]),
    "LeastFive": num(least[5]), "LeastFiveFactored": factor(least[5]),
    "LeastFound": str(len(least)),
    "OEISTerms": num(R["a038547_terms"]),
    "DiffTop": sci(top["diff"]),
    "GOne": verdict(g1), "GTwoA": verdict(g2a), "GTwoB": verdict(g2b),
    "GThreeA": verdict(g3a), "GThreeB": verdict(g3b),
    "DeltaTop": dec(abs(delta[-1]) * 100, 1), "DeltaFirst": dec(abs(delta[0]) * 100, 1),
    "EvenOverOdd": dec((top["polite_even"] / top["polite_odd"] - 1) * 100, 1),
    "StepMin": dec(min(steps), 4), "StepMax": dec(max(steps), 4),
    "HalfLnTen": dec(0.5 * math.log(10), 4),
    "LeVequeMonotone": "да" if leveque_monotone else "нет",
    "DiffScaledMax": dec_up(scaled, 3),
    "PongFirstFailS": str(pong_fail_s), "PongFirstFailN": num(pong_fail["least"]),
    "PongFirstFailPow": num(pong_fail["three_pow"]),
}

rows = []
for r, dl in zip(table, delta):
    rows.append(" & ".join([f"${power(r['N'])}$", num(r["impolite"]), num(r["polite_odd"]),
                            num(r["polite_even"]), f"${dec(dl * 100, 1)}$", f"${dec(r['mean'], 4)}$",
                            f"${dec(r['leveque'], 4)}$", f"${sci(r['diff'])}$"]) + r" \\")
macros["ResultsRows"] = "\n".join(rows)

out = ["% Порождено experiment/to_tex.py из experiment/results.json; руками не править."]
out += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in macros.items()]
(ROOT / "paper" / "results.tex").write_text("\n".join(out) + "\n", encoding="utf-8")
print("макросов:", len(macros))
