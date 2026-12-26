"""Independent verifier (pure stdlib) for #703 exact-table families.
Checks each family in results.json: size equals claimed T(n,r), no member
has size r, no two members intersect in exactly r elements. Also checks
the Frankl-Furedi construction size formula. Negative controls included.
Note: optimality (upper bound) rests on the MILP dual bound in solve.py
logs; this verifier certifies the lower-bound families independently."""
import json, itertools, sys
from math import comb

def ff(n, r):
    small = sum(comb(n, k) for k in range(r))
    if (n + r) % 2 == 1:
        big = sum(comb(n, k) for k in range((n + r) // 2 + 1, n + 1))
    else:
        big = 2 * sum(comb(n - 1, k) for k in range((n + r) // 2, n))
    return small + big

def check_family(n, r, fam):
    assert len(set(fam)) == len(fam)
    assert all(0 <= a < (1 << n) for a in fam)
    assert all(bin(a).count("1") != r for a in fam), "member of size r"
    bad = [(a, b) for a, b in itertools.combinations(fam, 2)
           if bin(a & b).count("1") == r]
    assert not bad, f"forbidden intersections: {bad[:3]}"

if __name__ == "__main__":
    out = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "results.json"))
    for k, v in sorted(out.items(), key=lambda kv: tuple(map(int, kv[0].split(",")))):
        n, r = map(int, k.split(","))
        assert v["FF"] == ff(n, r), (k, v["FF"], ff(n, r))
        check_family(n, r, v["family"])
        assert len(v["family"]) == v["T"]
        print(f"PASS T({n},{r})>={v['T']} family valid; FF construction={v['FF']}")
    # Negative controls
    for name, n, r, fam in [("size-r member", 4, 2, [0b0011]),
                            ("intersection exactly r", 4, 2, [0b0111, 0b1011])]:
        try:
            check_family(n, r, fam)
            print(f"FAIL negative control accepted: {name}"); sys.exit(1)
        except AssertionError:
            print(f"PASS negative control rejected: {name}")
