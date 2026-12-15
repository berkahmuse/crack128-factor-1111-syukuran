from math import gcd, isqrt
from os import environ, listdir, path

# Primes <= 53 and their product (primorial) for one batch gcd per number.
# Benchmarked interleaved against <=47 and <=61 on p1+p2 and a hard mix:
# <=53 was fastest or tied on both; <=61 only won the hard-mix average.
_SMALL = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53)
_PRIMORIAL = 32589158477190044730

# Brent batch size (steps between gcds); inner loop unrolled by 8 below.
# Benchmarked batch 32/64/128 x chunk 1/4/8/16 plus manual unroll:
# batch 64 + manual unroll-8 gave the best semiprime min/avg.
_BATCH = 64


def _is_prime(n):
    # Deterministic Miller-Rabin for n < 2^64, adaptive base count.
    # Caller guarantees n is odd, > 53, and coprime to all primes <= 53.
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    if n < 4759123141:
        bases = (2, 7, 61)
    elif n < 2152302898747:
        bases = (2, 3, 5, 7, 11)
    elif n < 341550071728321:
        bases = (2, 3, 5, 7, 11, 13, 17)
    else:
        bases = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
    for a in bases:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _brent(n):
    # Pollard rho, Brent cycle search, gcd every _BATCH steps, inner loops
    # manually unrolled by 8 (q modulo deferred to each unrolled block).
    # Deterministic: polynomial x^2 + c with c = 1, 2, 3, ... on retry.
    batch = _BATCH
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        x = ys = 0
        while g == 1:
            x = y
            i = r
            while i >= 8:
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                i -= 8
            while i:
                y = (y * y + c) % n
                i -= 1
            k = 0
            while k < r and g == 1:
                ys = y
                lim = batch if batch < r - k else r - k
                i = lim
                while i >= 8:
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    q %= n
                    i -= 8
                while i:
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                    i -= 1
                g = gcd(q, n)
                k += lim
            r <<= 1
        if g == n:
            # Backtrack one step at a time from the last saved y.
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
            if g == n:
                c += 1
                continue
        return g


def _factor_into(n, out):
    # Iterative stack; appends prime factors of n (unsorted) to out.
    stack = [n]
    small = _SMALL
    primorial = _PRIMORIAL
    while stack:
        n = stack.pop()
        if n == 1:
            continue
        g = gcd(n, primorial)
        if g > 1:
            for p in small:
                if g % p == 0:
                    while n % p == 0:
                        out.append(p)
                        n //= p
                    if n == 1:
                        break
            if n == 1:
                continue
            if n < 3481:  # 59^2; no factor <= 53 means prime below this
                out.append(n)
                continue
        if _is_prime(n):
            out.append(n)
            continue
        # Perfect square (prime squares would make Brent walk sqrt(p) steps).
        r = isqrt(n)
        if r * r == n:
            stack.append(r)
            stack.append(r)
            continue
        # Perfect cube.
        r = round(n ** (1.0 / 3.0))
        for cand in (r - 1, r, r + 1):
            if cand > 1 and cand * cand * cand == n:
                stack.append(cand)
                stack.append(cand)
                stack.append(cand)
                break
        else:
            d = _brent(n)
            stack.append(d)
            stack.append(n // d)


def main():
    in_dir = environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for entry in listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    if name is None:
        name = listdir(in_dir)[0]
    with open(path.join(in_dir, name), "rb") as f:
        data = f.read().split()
    nums = [int(tok) for tok in data[1:]]
    cache = {}
    lines = []
    for x in nums:
        line = cache.get(x)
        if line is None:
            factors = []
            _factor_into(x, factors)
            factors.sort()
            line = " ".join(map(str, factors))
            cache[x] = line
        lines.append(line)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(lines))
        f.write("\n")


if __name__ == "__main__":
    main()
