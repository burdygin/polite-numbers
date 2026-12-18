"""Проверки: python -m unittest discover src"""
import pathlib
import unittest

import polite
from polite import count_by_definition, count_by_divisors, read_bfile, run_sum, runs_of

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"


class Checks(unittest.TestCase):
    def test_hand_cases(self):                        # посчитано вручную
        self.assertEqual(run_sum(2, 3), 9)
        self.assertEqual(runs_of(9), [(2, 3), (4, 2), (9, 1)])
        self.assertEqual(runs_of(15), [(1, 5), (4, 3), (7, 2), (15, 1)])
        self.assertEqual(runs_of(8), [(8, 1)])

    def test_pong_table(self):                        # таблица 1 у Понга (2007): записи 45
        lengths = sorted(k for _, k in runs_of(45))
        self.assertEqual(lengths, [1, 2, 3, 5, 6, 9])

    def test_powers_of_two(self):                     # только запись из одного слагаемого
        self.assertTrue(all(runs_of(2 ** j) == [(2 ** j, 1)] for j in range(13)))

    def test_counts_match_runs(self):                 # быстрый перебор = медленный перебор
        total, odd = count_by_definition(600)
        for n in range(1, 601):
            r = runs_of(n)
            self.assertEqual(total[n], len(r))
            self.assertEqual(odd[n], sum(k % 2 for _, k in r))

    def test_divisor_sieve(self):                     # решето = прямой перебор делителей
        total, small = count_by_divisors(600)
        for n in range(1, 601):
            odd = [d for d in range(1, n + 1, 2) if n % d == 0]
            self.assertEqual(total[n], len(odd))
            self.assertEqual(small[n], sum(d * d < 2 * n for d in odd))

    def test_primes(self):                            # простые до 50 выписаны вручную
        is_prime = polite.primes_upto(50)
        self.assertEqual([p for p in range(51) if is_prime[p]],
                         [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47])

    def test_pong_form(self):                         # 2^d * p с p > 2^(d+1); пример Понга — 2·5 = 10
        is_prime = polite.primes_upto(100)
        self.assertEqual([n for n in range(1, 41) if polite.pong_form(n, is_prime)],
                         [3, 5, 7, 10, 11, 13, 14, 17, 19, 22, 23, 26, 29, 31, 34, 37, 38])

    def test_oeis_odd_divisors(self):                 # A001227: число нечётных делителей
        ref = read_bfile(DATA / "b001227.txt")
        total, _ = count_by_divisors(10000)
        self.assertEqual(len(ref), 10000)
        self.assertTrue(all(total[n] == ref[n] for n in range(1, 10001)))

    def test_oeis_politeness(self):                   # A069283: записей из двух и более слагаемых
        ref = read_bfile(DATA / "b069283.txt")
        total, _ = count_by_definition(10000)
        self.assertTrue(all(total[n] - 1 == ref[n] for n in range(1, 10001)))


if __name__ == "__main__":
    unittest.main()
