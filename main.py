import math
import itertools
import rabin

def is_prime(n: int) -> bool:
    if n <= 1:
        return False
    if n <= 3:
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    # Check divisors of the form 6k ± 1 up to sqrt(n)
    for i in range(5, math.isqrt(n) + 1, 6):
        if n % i == 0 or n % (i + 2) == 0:
            return False
    return True

def finite_field_compute_irreduciblepoly( p, exp ):
    tuples = list(itertools.product(range(p), repeat=exp+1))
    nonzerotuples = []
    for tuple in tuples:
        if tuple[-1] != 0:
            nonzerotuples.append(tuple)
    for tuple in nonzerotuples:
        if rabin.is_irreducible(tuple,p):
            return tuple
    return []

    # below home-brewed code that works for exp <= 2 by checking if poly has a root mod p
    irreduciblepoly = []
    for tuple in nonzerotuples:
        hasroot = False
        for r in range(p):
            if r == 0:
                continue
            val = 0
            for j in range(exp+1):
                val += tuple[j]*(r ** j)
            # print(p, exp, tuple, r, val)
            if val % p == 0:
                hasroot = True
                break
        if not hasroot:
            irreduciblepoly = tuple
            print(p,exp,irreduciblepoly)
            break
    if irreduciblepoly == []:
        print( "Error no irreducible polynomial found mod p")
        return
    irreduciblepoly = irreduciblepoly[::-1] # reverse the tuple
    return irreduciblepoly

def poly_mul_mod(a, b, mod_poly, p):
    # Multiply polynomials a and b over GF(p)
    res = [0] * (len(a) + len(b) - 1)
    for i, ca in enumerate(a):
        for j, cb in enumerate(b):
            res[i + j] = (res[i + j] + ca * cb) % p
    # Reduce modulo mod_poly
    deg_mod = len(mod_poly) - 1
    inv_lead = pow(mod_poly[-1], -1, p)  # Modular inverse of leading coeff
    while len(res) >= len(mod_poly):
        if res[-1] != 0:
            factor = (res[-1] * inv_lead) % p
            shift = len(res) - len(mod_poly)
            for i in range(len(mod_poly)):
                res[shift + i] = (res[shift + i] - factor * mod_poly[i]) % p
        res.pop()  # Remove the zeroed-out leading term

    return res

def finite_field_compute_quadraticresidues( p, exp ):
    num_nodes = p ** exp
    irreduciblepoly = finite_field_compute_irreduciblepoly(p, exp)
    if irreduciblepoly == ():
        return
    tuples = list(itertools.product(range(p), repeat=exp))
    S = []
    for tuple in tuples:
        qr = poly_mul_mod(tuple,tuple,irreduciblepoly,p)
        # print (tuple, irreduciblepoly, qr)
        S += [qr]
    return S

def build_hypercube_from_scratch(n):
    num_nodes = 2 ** n
    edges = []

    # Check every pair of nodes
    for i in range(num_nodes):
        for j in range(i + 1, num_nodes):
            # Bitwise XOR shows which bits are different
            xor_result = i ^ j

            # If the bitwise result is a power of 2, they differ by exactly 1 bit
            if xor_result > 0 and (xor_result & (xor_result - 1)) == 0:
                # Format integer to binary string padded to 'n' bits
                node_i = format(i, f"0{n}b")
                node_j = format(j, f"0{n}b")
                edges.append((node_i, node_j))

    return edges

def build_Paleygraph_from_scratch(p,exp):
    num_nodes = p ** exp
    edges = []
    S = finite_field_compute_quadraticresidues(p, exp)
    # print(p, exp, S)
    tuples = list(itertools.product(range(p), repeat=exp))
    for i,tuple1 in enumerate(tuples):
        for j,tuple2 in enumerate(tuples):
            if i < j:
                tuplem = [0, ] * exp
                for c in range(exp):
                    tuplem[c] = (tuple2[c] - tuple1[c]) % p
                # print( "tuplem: ", tuplem )
                if tuplem in S:
                    edges.append((i, j))
    return edges

def output_to_flagcalc_file(fn, name, edges):
    with open(fn, "w") as f:
        f.write(f"/* #name={name} */\n")
        n = 0
        for edge in edges:
            f.write(f"a{edge[0]}a{edge[1]} ")
            n += 1
            if n == 8:
                f.write("\n")
                n = 0
        f.write("\nEND END\n")
# Generate edges for a 4D hypercube (Tesseract)

for n in range(1, 11):
    hypercube_edges = build_hypercube_from_scratch(n)
    output_to_flagcalc_file(f"hypercube{n}.fcg", f"hypercube{n}", hypercube_edges)

for p in range(654):
    if is_prime(p):
        for exp in range(1,5):
            if (p ** exp) % 4 == 1:
                if (p < 7 and exp < 5) or (p < 12 and exp < 2) or (p < 18 and exp < 3) or exp < 2:
                    Paleygraph_edges = build_Paleygraph_from_scratch(p,exp)
                    output_to_flagcalc_file(f"Paleygraph{p ** exp}.fcg", f"Paleygraph{p ** exp}", Paleygraph_edges)
