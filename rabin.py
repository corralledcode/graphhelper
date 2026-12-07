def poly_mod(a, b, p):
    a = list(a)
    while len(a) >= len(b):
        if a[-1] != 0:
            coeff = a[-1] * pow(b[-1], -1, p) % p
            shift = len(a) - len(b)
            for i in range(len(b)):
                a[shift + i] = (a[shift + i] - coeff * b[i]) % p
        a.pop()
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a

def poly_mul_mod(a, b, mod_poly, p):
    res = [0] * (len(a) + len(b) - 1)
    for i, ca in enumerate(a):
        for j, cb in enumerate(b):
            res[i + j] = (res[i + j] + ca * cb) % p
    return poly_mod(res, mod_poly, p)

def poly_pow_mod(base, exp, mod_poly, p):
    res = [1]
    base = poly_mod(base, mod_poly, p)
    while exp > 0:
        if exp & 1:
            res = poly_mul_mod(res, base, mod_poly, p)
        base = poly_mul_mod(base, base, mod_poly, p)
        exp >>= 1
    return res

def poly_gcd(a, b, p):
    while any(b):
        a, b = b, poly_mod(a, b, p)
    inv = pow(a[-1], -1, p)
    return [(c * inv) % p for c in a]

def prime_factors(n):
    factors = set()
    d = 2
    while d * d <= n:
        while n % d == 0:
            factors.add(d)
            n //= d
        d += 1
    if n > 1:
        factors.add(n)
    return factors

def is_irreducible(f, p):
    # f is a list of coefficients [c0, c1, ..., cn] mod p
    f = [c % p for c in f]
    while len(f) > 1 and f[-1] == 0:
        f.pop()
    n = len(f) - 1
    if n <= 0:
        return False
    if n == 1:
        return True

    # Make f monic
    inv = pow(f[-1], -1, p)
    f = [(c * inv) % p for c in f]

    x = [0, 1]
    for q in prime_factors(n):
        m = n // q
        x_pm = poly_pow_mod(x, p**m, f, p)
        diff = list(x_pm)
        if len(diff) < 2:
            diff += [0] * (2 - len(diff))
        diff[1] = (diff[1] - 1) % p
        while len(diff) > 1 and diff[-1] == 0:
            diff.pop()
        g = poly_gcd(f, diff, p)
        if len(g) > 1 or g[0] != 1:
            return False

    x_pn = poly_pow_mod(x, p**n, f, p)
    return x_pn == x
