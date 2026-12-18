"""Числа для статьи: experiment/results.json -> paper/results.tex (макросы LaTeX).

В тексте статьи нет ни одного числа из опыта, набранного руками: всё идёт отсюда.
"""
import json
import math
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
R = json.loads((ROOT / "experiment" / "results.json").read_text(encoding="utf-8"))


def num(x):
    """Целое с тонкими пробелами по разрядам: 1\\,000\\,000."""
    return f"{x:,}".replace(",", "\\,")


def dec(x, digits):
    """Дробное с запятой: 0{,}4238."""
    return f"{x:.{digits}f}".replace(".", "{,}")


def sci(x):
    """Малое число в виде 1{,}33 \\cdot 10^{-3}."""
    m, e = f"{x:.2e}".split("e")
    return f"{m.replace('.', '{,}')} \\cdot 10^{{{int(e)}}}"


def power(n):
    """10^k для степеней десяти, иначе число."""
    k = len(str(n)) - 1
    return f"10^{{{k}}}" if n == 10 ** k else num(n)


def yes(flag):
    return "да" if flag else "нет"


macros = {
    "PythonVersion": R["python"],
    "LimitN": f"${power(R['limit'])}$",
    "AgreeTotal": yes(R["agree_total"]),
    "AgreeOdd": yes(R["agree_odd"]),
    "SecDef": dec(R["seconds_definition"], 1),
    "SecDiv": dec(R["seconds_divisors"], 1),
    "LeastMatchesOEIS": yes(R["least_matches_oeis"]),
    "OnlyEvenOneRecord": yes(R["only_even_one_record"]),
    "OnlyEvenFirst": ", ".join(num(n) for n in R["only_even_first"]),
}
least = {int(r): n for r, n in R["least"].items()}
macros["LeastTwo"] = num(least[2])
macros["LeastThree"] = num(least[3])
macros["LeastMaxR"] = str(max(least))
macros["LeastMaxN"] = num(least[max(least)])
macros["LeastMissing"] = ", ".join(map(str, R["least_missing_r"])) or "нет"

top = R["table"][-1]
first = R["table"][0]
macros.update({
    "PoliteOddTop": num(top["polite_odd"]), "PoliteEvenTop": num(top["polite_even"]),
    "ImpoliteTop": num(top["impolite"]), "OnlyEvenTop": num(top["only_even"]),
    "MeanTop": dec(top["mean"], 4), "LeVequeTop": dec(top["leveque"], 4),
    "DiffTop": sci(top["diff"]), "DiffFirst": sci(first["diff"]),
    "ImpoliteArePowers": yes(all(r["impolite_are_powers_of_two"] for r in R["table"])),
})

# Гипотезы автора и критерий верности (research/problem.md) — по правилам, записанным до запуска
table = R["table"]
delta = [(r["polite_odd"] - r["polite_even"]) / (r["polite_odd"] + r["polite_even"]) for r in table]
means = [r["mean"] for r in table]
steps = [means[i + 1] - means[i] for i in range(len(means) - 1)]
least_r = {int(r): n for r, n in R["least"].items()}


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


kinds = [least_r[r] for r in (2, 3, 4)]
g1 = any(map(is_power_of_three, kinds)) and any(map(is_product_of_distinct_odd_primes, kinds))
g2a = abs(delta[-1]) < 0.1
g2b = all(abs(delta[i + 1]) < abs(delta[i]) for i in range(len(delta) - 1))
g3a = steps[-1] < steps[0] / 2
g3b = max(steps) / min(steps) < 1.2
absdiff = [abs(r["diff"]) for r in table]
leveque_monotone = all(absdiff[i + 1] < absdiff[i] for i in range(len(absdiff) - 1))
scaled = max(abs(r["diff"]) * r["N"] ** 0.5 for r in table)


def verdict(flag):
    return "принята" if flag else "отвергнута"


macros.update({
    "GOne": verdict(g1), "GTwoA": verdict(g2a), "GTwoB": verdict(g2b),
    "GThreeA": verdict(g3a), "GThreeB": verdict(g3b),
    "DeltaTop": dec(abs(delta[-1]) * 100, 1), "DeltaFirst": dec(abs(delta[0]) * 100, 1),
    "StepFirst": dec(steps[0], 3), "StepLast": dec(steps[-1], 3),
    "LeVequeMonotone": "да" if leveque_monotone else "нет",
    "DiffScaledMax": dec(scaled, 3), "HalfLnTen": dec(0.5 * math.log(10), 3),
    "LeastFour": num(least_r[4]), "LeastFive": num(least_r[5]),
    "PongFirstFailS": str(R["pong_3pow_fails_own"][0]),
    "PongFirstFailN": num(next(row["least"] for row in R["pong_3pow_own"] if row["s"] == R["pong_3pow_fails_own"][0])),
    "PongFirstFailPow": num(next(row["three_pow"] for row in R["pong_3pow_own"] if row["s"] == R["pong_3pow_fails_own"][0])),
    "PongIffPrime": "да" if R["pong_3pow_oeis_iff_prime"] else "нет",
    "OEISTerms": num(R["a038547_terms"]),
    "EvenLeOdd": "да" if R["even_le_odd"] else "нет",
    "OnlyEvenIsPongForm": "да" if R["only_even_is_pong_form"] else "нет",
})

rows = []
for r, dl in zip(R["table"], delta):
    rows.append(" & ".join([f"${power(r['N'])}$", num(r["impolite"]), num(r["polite_odd"]),
                            num(r["polite_even"]), f"${dec(dl * 100, 1)}$", f"${dec(r['mean'], 4)}$",
                            f"${dec(r['leveque'], 4)}$", f"${sci(r['diff'])}$"]) + r" \\")
macros["ResultsRows"] = "\n".join(rows)

out = ["% Порождено experiment/to_tex.py из experiment/results.json; руками не править."]
out += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in macros.items()]
(ROOT / "paper" / "results.tex").write_text("\n".join(out) + "\n", encoding="utf-8")
print("макросов:", len(macros))
