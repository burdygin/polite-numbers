"""Числа для статьи: experiment/results.json -> paper/results.tex (макросы LaTeX).

В тексте статьи нет ни одного числа из опыта, набранного руками: всё идёт отсюда.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
R = json.loads((ROOT / "experiment" / "results.json").read_text(encoding="utf-8"))


def num(x):
    """Целое с тонкими пробелами по разрядам: 1\\,000\\,000."""
    return f"{x:,}".replace(",", "\\,")


def dec(x, digits):
    """Дробное с запятой: 0{,}4238."""
    return f"{x:.{digits}f}".replace(".", "{,}")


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
    "DiffTop": dec(top["diff"], 5), "DiffFirst": dec(first["diff"], 5),
    "ImpoliteArePowers": yes(all(r["impolite_are_powers_of_two"] for r in R["table"])),
})

rows = []
for r in R["table"]:
    rows.append(" & ".join([f"${power(r['N'])}$", num(r["impolite"]), num(r["polite_odd"]),
                            num(r["polite_even"]), num(r["only_even"]), f"${dec(r['mean'], 4)}$",
                            f"${dec(r['leveque'], 4)}$", f"${dec(r['diff'], 5)}$"]) + r" \\")
macros["ResultsRows"] = "\n".join(rows)

out = ["% Порождено experiment/to_tex.py из experiment/results.json; руками не править."]
out += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in macros.items()]
(ROOT / "paper" / "results.tex").write_text("\n".join(out) + "\n", encoding="utf-8")
print("макросов:", len(macros))
