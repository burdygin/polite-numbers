"""Функции работы. Эксперимент их только вызывает.

Запись числа n — пара (a, k): n = a + (a + 1) + ... + (a + k - 1), где a >= 1, k >= 1,
как `runs` в lean/Polite.lean. Запись с k = 1 — само число n.
"""
from array import array


def run_sum(a, k):
    """a + (a + 1) + ... + (a + k - 1)."""
    return sum(range(a, a + k))


def runs_of(n):
    """Все записи n прямым перебором: для каждого первого слагаемого числа прибавляются по одному."""
    found = []
    for a in range(1, n + 1):
        s, k = 0, 0
        while s < n:
            s += a + k
            k += 1
        if s == n:
            found.append((a, k))
    return found


def count_by_definition(limit):
    """Для каждого n <= limit: сколько всего записей и сколько с нечётным числом слагаемых.

    Перебор прямо по определению: от каждого первого слагаемого a сумма растёт по одному
    слагаемому, пока не превысит limit; каждая промежуточная сумма — запись этого числа.
    """
    total = array("l", [0]) * (limit + 1)
    odd = array("l", [0]) * (limit + 1)
    for a in range(1, limit + 1):
        s, k = a, 1
        while s <= limit:
            total[s] += 1
            if k % 2:
                odd[s] += 1
            k += 1
            s += a + k - 1
    return total, odd


def count_by_divisors(limit):
    """Для каждого n <= limit: число нечётных делителей d и число тех из них, у которых d * d < 2n.

    Решето по нечётным d. Теоремы 1 и 3 (lean/Polite.lean) говорят, что это те же числа,
    что у count_by_definition; эксперимент сверяет оба способа.
    """
    total = array("l", [0]) * (limit + 1)
    small = array("l", [0]) * (limit + 1)
    for d in range(1, limit + 1, 2):
        first_small = d * d // 2 + 1          # наименьшее n с d * d < 2n
        for n in range(d, limit + 1, d):
            total[n] += 1
        start = max(d, -(-first_small // d) * d)
        for n in range(start, limit + 1, d):
            small[n] += 1
    return total, small


def read_bfile(path):
    """Последовательность OEIS из b-файла: словарь n -> a(n)."""
    values = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.split()
            if len(parts) == 2 and not line.startswith("#"):
                values[int(parts[0])] = int(parts[1])
    return values


def primes_upto(limit):
    """Решето Эратосфена: bytearray, где is_prime[p] == 1 ровно для простых p <= limit."""
    is_prime = bytearray([1]) * (limit + 1)
    is_prime[0:2] = b"\x00\x00"
    for p in range(2, int(limit ** 0.5) + 1):
        if is_prime[p]:
            is_prime[p * p::p] = bytearray(len(range(p * p, limit + 1, p)))
    return is_prime


def pong_form(n, is_prime):
    """Вид 2^d * p, p — нечётное простое, p > 2^(d+1) (Понг, 2007, с. 4, п. 4)."""
    d = 0
    while n % 2 == 0:
        n //= 2
        d += 1
    return n > 2 and bool(is_prime[n]) and n > 2 ** (d + 1)
