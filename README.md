# Erdős Problem #703: exact small values T(n,r) for r=2,3 (n≤9)

## Claim (finite partial advance; not a solution of #703, no prize claim)

Let T(n,r) be the maximum size of a family F of subsets of {1,…,n} with
|A∩B| ≠ r for all A,B ∈ F (including A=B, so no member has size r).
Exact values, each equal to the Frankl–Füredi construction size:

| n | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|
| T(n,2) | 5 | 7 | 12 | 19 | 37 | 67 | 140 |
| T(n,3) | – | 12 | 18 | 29 | 43 | 74 | 120 |

Optimal families are in `results.json`. In particular the
Frankl–Füredi construction is already optimal for every n≤9, r∈{2,3}
checked here. No claim is made for n≥10 (searches were running at
packaging time) or about the exact threshold where their theorem starts
to apply in general.

## Prior work (declared honestly)

- Frankl (1977) determined T(n,1) for all n. Frankl–Füredi (1984)
  proved that for fixed r and n sufficiently large in terms of r, the
  extremal family is {A : |A|>(n+r)/2 or |A|<r} (n+r odd) resp.
  {A : |A∖{1}|≥(n+r)/2 or |A|<r} (n+r even). Frankl–Rödl (1987)
  answered the second question of #703 affirmatively. The asymptotic
  problem is solved; what is computed here is the exact small-n table
  and optimality of that construction in this range.
- No exact small-n table for T(n,r), r≥2, was located in the novelty
  search below (OEIS keyword search found no such sequence; the
  Erdős Problem a Day page for #703, checked 2026-12-26, showed no
  submission; no Dec-2026 Zenodo claim for #703 exact values was
  located). Absence of a located source is not proof none exists;
  small cases may well have been computed before without being
  recorded where we searched. The $250 prize attached to #703 concerns
  the original question, not this table; no prize eligibility is claimed.

## Novelty check (2026-12-26)

erdosproblems.com/703 (statement, Frankl/Frankl–Füredi/Frankl–Rödl
references); erdosproblemaday.com/problem/703; OEIS keyword search for
families avoiding a prescribed intersection size (no T(n,r) sequence
located, hence no b-file/Links to check); Zenodo/DataCite and web
search for Erdős 703 exact values, December 2026.

## How exactness is established / how to check

Maximum independent set in the conflict graph on subsets of size ≠r
(edge iff intersection exactly r). Sets of size <r and the full set are
always includable and are fixed in. Two independent exact methods:

1. MILP (`solve.py`, SciPy/HiGHS, with recursion pattern cuts
   T(n,r) ≤ T(n−s,r−|pattern|)+…): proved all entries with n≤8.
2. MaxSAT (`solve_maxsat.py`, PySAT RC2; `pip install python-sat`):
   proved T(8,2)=67 (cross-check), T(9,2)=140, T(9,3)=120.

Independent verification of the families (pure stdlib) plus negative
controls:

    nice -n 10 python3 verify.py
    # PASS T(9,2)>=140 family valid; FF construction=140
    # PASS T(9,3)>=120 family valid; FF construction=120
    # PASS negative control rejected: size-r member
    # PASS negative control rejected: intersection exactly r

Optimality (upper bound) rests on the exact solvers' dual/MaxSAT
optimality; the verifier certifies the lower-bound families and the
construction-size formula independently.

## Disclosure

Prepared with AI assistance (Muse (Meta) Spark 1.3). David Balsa
authorized this work and did not personally check the mathematics.
Not peer reviewed.
