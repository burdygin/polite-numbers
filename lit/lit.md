# Источники

DOI проверены по каталогу Crossref 18.12.2026.

1. W. J. LeVeque. On representations as a sum of consecutive integers. Canadian Journal of Mathematics 2 (1950),
   399–405. doi:10.4153/CJM-1950-036-3. Откуда утверждение: с. 399, теорема 1 (записей столько, сколько нечётных
   делителей) и теорема 2 (среднее $\frac12\log n + \frac{2C + \log 2 - 1}{2} + O(n^{-1/2})$, $C$ — постоянная Эйлера).
2. W. Y. Pong. Sums of consecutive integers. The College Mathematics Journal 38:2 (2007), 119–123.
   doi:10.1080/07468342.2007.11922226; препринт arXiv:math/0701149. Откуда утверждение: с. 2–3, теорема о
   соответствии с делителем и длине записи ($k < \sqrt{2n}$ — нечётная длина); таблица 1 (записи 45); с. 4 —
   чётных записей не больше нечётных.
3. The OEIS Foundation. The On-Line Encyclopedia of Integer Sequences: A001227 (число нечётных делителей), A069283
   (число записей из двух и более слагаемых), A038547 (наименьшее число с ровно $n$ нечётными делителями).
   https://oeis.org. b-файлы в `data/`, лицензия CC BY-SA 4.0.
4. The mathlib Community. The Lean mathematical library. CPP 2020, 367–381. doi:10.1145/3372885.3373824.

Чем работа отличается: утверждения известны; новое — их доказательство на Lean 4 (в Mathlib v4.31.0 их нет) и
вычислительная сверка до $10^6$ двумя независимыми способами.
