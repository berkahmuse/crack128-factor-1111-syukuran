# Crack 128 Big Numbers: Fastest Python Factorer

[![make.fun](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/berkahmuse/crack128-factor-1111-syukuran/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/berkahmuse/crack128-factor-1111-syukuran/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

Entry for the make.fun bounty
`u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb`:
factor up to 128 integers (2 <= X <= 2^62 - 1) into sorted prime factors,
fastest CPU time wins, 0.75 s cap per test including Python startup.

`main.py` (Python 3.13, standard library only) reads the single `.in` file
from `MAKEFUN_INPUT_DIR` (fallback `/input`) and writes the matching `.out`
to `MAKEFUN_OUTPUT_DIR` (fallback `/output`).

## Method

- One batch gcd against the primorial of primes <= 53 strips small factors
  (benchmarked against <= 47 and <= 61; <= 53 was fastest or tied).
- Deterministic Miller-Rabin for < 2^64 with adaptive base count by size
  (3 bases below 4.76e9, 5 below 2.15e12, 7 above), so large primes cost
  seven `pow` calls and medium numbers fewer.
- Perfect-square (`isqrt`) and perfect-cube checks after Miller-Rabin, so
  prime squares/cubes never enter Pollard rho.
- Pollard rho with Brent cycle search, gcd batched every 64 steps, inner
  loops manually unrolled by 8 with the product modulo deferred to each
  block (benchmarked batch 32/64/128, chunk 1/4/8/16; batch 64 + unroll-8
  won on semiprime mixes). Deterministic polynomial `x^2 + c`, c = 1, 2, ...
- Per-X result cache; iterative factor stack; no heavy imports or sieves,
  keeping startup minimal.

All four public examples reproduce byte-identically.
