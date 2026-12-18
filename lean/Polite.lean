import Mathlib

/-!
# Суммы подряд идущих натуральных чисел

Листок ОКТЧ 13 «Разбиения», задача 9: какие натуральные числа можно разбить в сумму
нескольких (больше одного) подряд идущих натуральных чисел?

Запись числа `n` — пара `(a, k)`: `n = a + (a + 1) + … + (a + k - 1)`, где `a ≥ 1` и `k ≥ 1`.
Запись с `k = 1` — само число `n`.

* `card_runs` — записей столько же, сколько нечётных делителей `n` (LeVeque, 1950, теорема 1);
* `polite_iff` — запись из двух и более слагаемых есть тогда и только тогда, когда `n` не степень двойки;
* `card_runs_odd_length` — записей с нечётным числом слагаемых столько же, сколько нечётных
  делителей `d` с `d * d < 2 * n`; `card_runs_even_length` — с чётным: `d * d > 2 * n`.
-/

open Finset

namespace Polite

/-- `runSum a k = a + (a + 1) + … + (a + k - 1)`: сумма `k` подряд идущих чисел, начиная с `a`. -/
def runSum (a k : ℕ) : ℕ := ∑ i ∈ range k, (a + i)

/-- Все записи `n` суммой подряд идущих положительных чисел: пары (первое слагаемое, число слагаемых).
Оба числа не больше `n`, поэтому перебор по `[1, n] × [1, n]` ничего не теряет (`mem_runs`). -/
def runs (n : ℕ) : Finset (ℕ × ℕ) :=
  ((Icc 1 n) ×ˢ (Icc 1 n)).filter (fun p => runSum p.1 p.2 = n)

/-- Нечётные делители `n`. -/
def oddDivisors (n : ℕ) : Finset ℕ := n.divisors.filter (fun d => Odd d)

/-! ### Сумма подряд идущих чисел

Формула лекции 6 `0 + 1 + … + (k - 1) = k (k - 1) / 2`, записанная без деления и вычитания. -/

theorem two_mul_runSum (a k : ℕ) : 2 * runSum a k + k = k * (2 * a + k) := by
  unfold runSum
  induction k with
  | zero => simp
  | succ k ih =>
    rw [sum_range_succ]
    calc 2 * (∑ i ∈ range k, (a + i) + (a + k)) + (k + 1)
        = (2 * ∑ i ∈ range k, (a + i) + k) + (2 * a + 2 * k + 1) := by ring
      _ = k * (2 * a + k) + (2 * a + 2 * k + 1) := by rw [ih]
      _ = (k + 1) * (2 * a + (k + 1)) := by ring

theorem le_runSum {a k : ℕ} (ha : 1 ≤ a) (hk : 1 ≤ k) : a ≤ runSum a k ∧ k ≤ runSum a k := by
  have h := two_mul_runSum a k
  constructor <;> nlinarith [Nat.mul_le_mul ha hk]

theorem mem_runs {n a k : ℕ} : (a, k) ∈ runs n ↔ 1 ≤ a ∧ 1 ≤ k ∧ runSum a k = n := by
  simp only [runs, mem_filter, mem_product, mem_Icc]
  constructor
  · rintro ⟨⟨⟨h1, _⟩, h2, _⟩, h⟩; exact ⟨h1, h2, h⟩
  · rintro ⟨h1, h2, h⟩
    have := le_runSum h1 h2
    exact ⟨⟨⟨h1, by omega⟩, h2, by omega⟩, h⟩

/-- Главное равенство: `k (2a + k - 1) = 2n`. Сомножители разной чётности. -/
theorem key {a k n : ℕ} (ha : 1 ≤ a) (h : runSum a k = n) : k * (2 * a + k - 1) = 2 * n := by
  have h2 := two_mul_runSum a k
  obtain ⟨b, rfl⟩ : ∃ b, a = b + 1 := ⟨a - 1, by omega⟩
  have : 2 * (b + 1) + k - 1 = 2 * b + 1 + k := by omega
  rw [this]; subst h; nlinarith

/-! ### Соответствие записей и нечётных делителей

Запись `(a, k)` переходит в нечётный из двух сомножителей `k` и `2a + k - 1`.
Обратно: нечётный делитель `d` и `e = 2n / d` дают запись длины `min d e`. -/

/-- Запись → нечётный делитель. -/
def toDiv (p : ℕ × ℕ) : ℕ := if Odd p.2 then p.2 else 2 * p.1 + p.2 - 1

/-- Нечётный делитель → запись. -/
def ofDiv (n d : ℕ) : ℕ × ℕ :=
  if d ≤ 2 * n / d then ((2 * n / d + 1 - d) / 2, d) else ((d + 1 - 2 * n / d) / 2, 2 * n / d)

theorem maps_to {n a k : ℕ} (ha : 1 ≤ a) (h : runSum a k = n) :
    toDiv (a, k) ∣ n ∧ Odd (toDiv (a, k)) := by
  have e := key ha h
  unfold toDiv
  by_cases ho : Odd k
  · simp only [ho, if_true]
    exact ⟨(Nat.Coprime.dvd_mul_left (Nat.coprime_two_right.mpr ho)).mp ⟨_, e.symm⟩, trivial⟩
  · simp only [ho, if_false]
    have ho' : Odd (2 * a + k - 1) := by
      rw [Nat.not_odd_iff_even] at ho
      obtain ⟨m, rfl⟩ := ho
      exact ⟨a + m - 1, by omega⟩
    exact ⟨(Nat.Coprime.dvd_mul_left (Nat.coprime_two_right.mpr ho')).mp
        ⟨k, by rw [← e, mul_comm]⟩, ho'⟩

theorem two_mul_div (m c : ℕ) : 2 * ((2 * m + 1) * c) / (2 * m + 1) = 2 * c := by
  rw [show 2 * ((2 * m + 1) * c) = (2 * m + 1) * (2 * c) by ring]
  exact Nat.mul_div_cancel_left _ (by omega)

theorem back {m c : ℕ} (hc : 1 ≤ c) :
    ofDiv ((2 * m + 1) * c) (2 * m + 1) ∈ runs ((2 * m + 1) * c) := by
  unfold ofDiv
  rw [two_mul_div]
  split_ifs with hle
  · rw [mem_runs]
    obtain ⟨t, rfl⟩ : ∃ t, c = m + 1 + t := ⟨c - (m + 1), by omega⟩
    have ha : (2 * (m + 1 + t) + 1 - (2 * m + 1)) / 2 = t + 1 := by omega
    rw [ha]
    refine ⟨by omega, by omega, ?_⟩
    have := two_mul_runSum (t + 1) (2 * m + 1)
    have e : (2 * m + 1) * (2 * (t + 1) + (2 * m + 1))
        = 2 * ((2 * m + 1) * (m + 1 + t)) + (2 * m + 1) := by ring
    omega
  · rw [mem_runs]
    obtain ⟨t, rfl⟩ : ∃ t, m = c + t := ⟨m - c, by omega⟩
    have ha : (2 * (c + t) + 1 + 1 - 2 * c) / 2 = t + 1 := by omega
    rw [ha]
    refine ⟨by omega, by omega, ?_⟩
    have := two_mul_runSum (t + 1) (2 * c)
    have e : (2 * c) * (2 * (t + 1) + 2 * c)
        = 2 * ((2 * (c + t) + 1) * c) + 2 * c := by ring
    omega

theorem left_inv {n a k : ℕ} (ha : 1 ≤ a) (hk : 1 ≤ k) (h : runSum a k = n) :
    ofDiv n (toDiv (a, k)) = (a, k) := by
  have e := key ha h
  unfold toDiv ofDiv
  by_cases ho : Odd k
  · simp only [ho, if_true]
    have hd : 2 * n / k = 2 * a + k - 1 := by
      rw [← e]; exact Nat.mul_div_cancel_left _ (by omega)
    rw [hd, if_pos (by omega)]
    exact Prod.ext (by show (_ : ℕ) = a; omega) rfl
  · simp only [ho, if_false]
    have hd : 2 * n / (2 * a + k - 1) = k := by
      rw [← e]; exact Nat.mul_div_cancel _ (by omega)
    rw [hd, if_neg (by omega)]
    exact Prod.ext (by show (_ : ℕ) = a; omega) rfl

theorem right_inv (m c : ℕ) : toDiv (ofDiv ((2 * m + 1) * c) (2 * m + 1)) = 2 * m + 1 := by
  unfold ofDiv toDiv
  rw [two_mul_div]
  split_ifs with hle h2 h2
  · rfl
  · exact absurd ⟨m, rfl⟩ h2
  · exact absurd h2 (by rw [Nat.not_odd_iff_even]; exact ⟨c, by ring⟩)
  · show 2 * ((2 * m + 1 + 1 - 2 * c) / 2) + 2 * c - 1 = 2 * m + 1
    omega

/-- Нечётный делитель `n ≥ 1` даёт запись `n`. -/
theorem ofDiv_mem {n d : ℕ} (hn : 1 ≤ n) (hd : d ∈ oddDivisors n) : ofDiv n d ∈ runs n := by
  obtain ⟨hd1, ⟨m, rfl⟩⟩ := mem_filter.mp hd
  obtain ⟨⟨c, rfl⟩, _⟩ := Nat.mem_divisors.mp hd1
  exact back (Nat.pos_of_mul_pos_left hn)

theorem toDiv_ofDiv {n d : ℕ} (hd : d ∈ oddDivisors n) : toDiv (ofDiv n d) = d := by
  obtain ⟨hd1, ⟨m, rfl⟩⟩ := mem_filter.mp hd
  obtain ⟨⟨c, rfl⟩, _⟩ := Nat.mem_divisors.mp hd1
  exact right_inv m c

theorem toDiv_mem {n : ℕ} {p : ℕ × ℕ} (hn : 1 ≤ n) (hp : p ∈ runs n) : toDiv p ∈ oddDivisors n := by
  obtain ⟨a, k⟩ := p
  obtain ⟨ha, _, h⟩ := mem_runs.mp hp
  have := maps_to ha h
  exact mem_filter.mpr ⟨Nat.mem_divisors.mpr ⟨this.1, by omega⟩, this.2⟩

theorem ofDiv_toDiv {n : ℕ} {p : ℕ × ℕ} (hp : p ∈ runs n) : ofDiv n (toDiv p) = p := by
  obtain ⟨a, k⟩ := p
  obtain ⟨ha, hk, h⟩ := mem_runs.mp hp
  exact left_inv ha hk h

/-! ### Теорема 1. Записей столько же, сколько нечётных делителей -/

theorem card_runs (n : ℕ) (hn : 1 ≤ n) : (runs n).card = (oddDivisors n).card :=
  card_nbij' toDiv (ofDiv n) (fun _ hp => toDiv_mem hn hp) (fun _ hd => ofDiv_mem hn hd)
    (fun _ hp => ofDiv_toDiv hp) (fun _ hd => toDiv_ofDiv hd)

/-! ### Теорема 2. Без записи из двух и более слагаемых остаются только степени двойки -/

theorem eq_one_of_odd_dvd {d m : ℕ} (hd : d ∣ 2 ^ m) (ho : Odd d) : d = 1 := by
  obtain ⟨j, _, rfl⟩ := (Nat.dvd_prime_pow Nat.prime_two).mp hd
  rcases Nat.eq_zero_or_pos j with rfl | hpos
  · rfl
  · exact absurd ho (by rw [Nat.not_odd_iff_even]; exact Nat.even_pow.mpr ⟨even_two, by omega⟩)

theorem toDiv_ne_one {a k : ℕ} (ha : 1 ≤ a) (hk : 2 ≤ k) : toDiv (a, k) ≠ 1 := by
  unfold toDiv
  split_ifs
  · show k ≠ 1; omega
  · show 2 * a + k - 1 ≠ 1; omega

theorem polite_iff (n : ℕ) (hn : 1 ≤ n) :
    (∃ a k, 1 ≤ a ∧ 2 ≤ k ∧ runSum a k = n) ↔ ¬ ∃ m, n = 2 ^ m := by
  constructor
  · rintro ⟨a, k, ha, hk, h⟩ ⟨m, hm⟩
    obtain ⟨hd, ho⟩ := maps_to ha h
    exact toDiv_ne_one ha hk (eq_one_of_odd_dvd (hm ▸ hd) ho)
  · intro hnot
    obtain ⟨j, u, ⟨m, rfl⟩, e⟩ := Nat.exists_eq_two_pow_mul_odd (n := n) (by omega)
    have hm : m ≠ 0 := by
      intro h0
      exact hnot ⟨j, by rw [e, h0]; ring⟩
    have hd : 2 * m + 1 ∈ oddDivisors n :=
      mem_filter.mpr ⟨Nat.mem_divisors.mpr ⟨⟨2 ^ j, by rw [e]; ring⟩, by omega⟩, ⟨m, rfl⟩⟩
    have hb := ofDiv_mem hn hd
    have hr := toDiv_ofDiv hd
    rcases hp : ofDiv n (2 * m + 1) with ⟨a, k⟩
    rw [hp] at hb hr
    obtain ⟨ha, hk, h⟩ := mem_runs.mp hb
    refine ⟨a, k, ha, ?_, h⟩
    by_contra hlt
    have hk1 : k = 1 := by omega
    rw [hk1] at hr
    have h1 : toDiv (a, 1) = 1 := by unfold toDiv; rw [if_pos odd_one]
    omega

/-! ### Теорема 3. Чётность числа слагаемых

У записи с нечётным числом слагаемых нечётный делитель `d = k` меньше второго сомножителя,
поэтому `d * d < 2n`; у записи с чётным — больше, поэтому `d * d > 2n`. -/

theorem toDiv_sq_lt_iff {n : ℕ} {p : ℕ × ℕ} (hp : p ∈ runs n) :
    toDiv p * toDiv p < 2 * n ↔ Odd p.2 := by
  obtain ⟨a, k⟩ := p
  obtain ⟨ha, hk, h⟩ := mem_runs.mp hp
  have e := key ha h
  unfold toDiv
  by_cases ho : Odd k
  · simp only [ho, if_true, iff_true]
    rw [← e]
    exact Nat.mul_lt_mul_of_pos_left (by omega) (by omega)
  · simp only [ho, if_false, iff_false, not_lt]
    rw [← e, mul_comm k]
    exact Nat.mul_le_mul_left _ (by omega)

theorem card_runs_odd_length (n : ℕ) (hn : 1 ≤ n) :
    ((runs n).filter (fun p => Odd p.2)).card
      = ((oddDivisors n).filter (fun d => d * d < 2 * n)).card := by
  apply card_nbij' toDiv (ofDiv n)
  · intro p hp
    obtain ⟨hp, ho⟩ := mem_filter.mp (mem_coe.mp hp)
    exact mem_coe.mpr (mem_filter.mpr ⟨toDiv_mem hn hp, (toDiv_sq_lt_iff hp).mpr ho⟩)
  · intro d hd
    obtain ⟨hd, hlt⟩ := mem_filter.mp (mem_coe.mp hd)
    have hm := ofDiv_mem hn hd
    refine mem_coe.mpr (mem_filter.mpr ⟨hm, (toDiv_sq_lt_iff hm).mp ?_⟩)
    rwa [toDiv_ofDiv hd]
  · intro p hp
    exact ofDiv_toDiv (mem_filter.mp (mem_coe.mp hp)).1
  · intro d hd
    exact toDiv_ofDiv (mem_filter.mp (mem_coe.mp hd)).1

theorem card_runs_even_length (n : ℕ) (hn : 1 ≤ n) :
    ((runs n).filter (fun p => ¬ Odd p.2)).card
      = ((oddDivisors n).filter (fun d => 2 * n < d * d)).card := by
  apply card_nbij' toDiv (ofDiv n)
  · intro p hp
    obtain ⟨hp, ho⟩ := mem_filter.mp (mem_coe.mp hp)
    have h1 := toDiv_mem hn hp
    have h2 : ¬ toDiv p * toDiv p < 2 * n := fun h => ho ((toDiv_sq_lt_iff hp).mp h)
    have h3 : toDiv p * toDiv p ≠ 2 * n := by
      intro h
      have ho' : Odd (toDiv p * toDiv p) := (mem_filter.mp h1).2.mul (mem_filter.mp h1).2
      rw [h] at ho'
      exact (Nat.not_odd_iff_even.mpr (even_two_mul n)) ho'
    exact mem_coe.mpr (mem_filter.mpr ⟨h1, by omega⟩)
  · intro d hd
    obtain ⟨hd, hlt⟩ := mem_filter.mp (mem_coe.mp hd)
    have hm := ofDiv_mem hn hd
    refine mem_coe.mpr (mem_filter.mpr ⟨hm, fun ho => ?_⟩)
    have := (toDiv_sq_lt_iff hm).mpr ho
    rw [toDiv_ofDiv hd] at this
    omega
  · intro p hp
    exact ofDiv_toDiv (mem_filter.mp (mem_coe.mp hp)).1
  · intro d hd
    exact toDiv_ofDiv (mem_filter.mp (mem_coe.mp hd)).1

/-! ### Проверка определений на малых числах

Lean проверяет доказательства, а то, что определения означают задуманное, проверяют примеры. -/

example : runSum 2 3 = 9 := rfl                                  -- 9 = 2 + 3 + 4
example : runs 9 = {(9, 1), (4, 2), (2, 3)} := by decide +kernel  -- полный перебор пар для 9
example : runs 6 = {(6, 1), (1, 3)} := by decide +kernel          -- чётное составное: 6 = 1 + 2 + 3
example : runs 8 = {(8, 1)} := by decide +kernel                  -- степень двойки: только 8
example : oddDivisors 12 = {1, 3} := by decide +kernel            -- фильтр Odd отбрасывает 2, 4, 6, 12
example : (runs 9).filter (fun p => Odd p.2) = {(9, 1), (2, 3)} := by decide +kernel  -- нечётные длины 1 и 3
example : (1, 5) ∈ runs 15 := mem_runs.mpr ⟨le_rfl, by norm_num, rfl⟩     -- 15 = 1 + 2 + 3 + 4 + 5
-- Следствие теоремы, а не проверка определения: у 1024 нет записи из двух и более слагаемых.
example : ¬ ∃ a k, 1 ≤ a ∧ 2 ≤ k ∧ runSum a k = 1024 :=
  fun h => (polite_iff 1024 (by norm_num)).mp h ⟨10, by norm_num⟩

#print axioms card_runs
#print axioms polite_iff
#print axioms card_runs_odd_length
#print axioms card_runs_even_length

end Polite
