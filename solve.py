import sys,time,json,itertools
from math import comb
import numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy import sparse

def ff(n,r):
    if r==0: return 2**(n-1)
    if r>n: return 2**n
    if r==n: return 2**n-1
    small=sum(comb(n,k) for k in range(r))
    if (n+r)%2==1:
        big=sum(comb(n,k) for k in range((n+r)//2+1,n+1))
    else:
        big=2*sum(comb(n-1,k) for k in range((n+r)//2,n))
    return small+big

EXACT={}
def seed():
    for n in range(0,15):
        EXACT[(n,0)]=2**(n-1) if n>=1 else 1
        EXACT[(n,1)]=ff(n,1)  # Frankl 1977, all n
        for r in range(n,15):
            EXACT[(n,r)]=2**n-1 if r==n else 2**n
    # computed earlier by MILP (will recompute in order anyway if requested)
    
def solve(n,r,tlimit=600):
    if (n,r) in EXACT and r<=1: return EXACT[(n,r)],None
    # free sets: |A|<r always includable; A=full set always includable
    free=[s for s in range(1<<n) if bin(s).count('1')<r or s==(1<<n)-1]
    subs=[s for s in range(1<<n) if bin(s).count('1')>=r and s!=(1<<n)-1 and bin(s).count('1')!=r]
    idx={s:i for i,s in enumerate(subs)}
    N=len(subs)
    edges=[]
    for i,a in enumerate(subs):
        for b in subs[i+1:]:
            if bin(a&b).count('1')==r: edges.append((i,idx[b]))
    rows=[];ubs=[]
    A=sparse.lil_matrix((len(edges),N))
    for e,(i,j) in enumerate(edges): A[e,i]=1;A[e,j]=1
    rows.append(A);ubs+=[1]*len(edges)
    # pattern cuts: fix intersection pattern on s elements, s=1,2
    for s in (1,2):
        if (n-s,r) not in EXACT: continue
        for S in itertools.combinations(range(n),s):
            smask=sum(1<<i for i in S)
            for pat in range(1<<s):
                pc=bin(pat).count('1')
                if (n-s,r-pc) not in EXACT: continue
                # bound counts free sets with this pattern too
                free_ct=sum(1 for a in free if a&smask==sum(1<<S[i] for i in range(s) if pat>>i&1))
                bound=EXACT[(n-s,r-pc)]-free_ct
                row=sparse.lil_matrix((1,N));cnt=0
                for a,j in idx.items():
                    if a&smask==sum(1<<S[i] for i in range(s) if pat>>i&1):
                        row[0,j]=1;cnt+=1
                if cnt>bound:
                    rows.append(row);ubs.append(bound)
    if N==0:
        EXACT[(n,r)]=len(free); return len(free),sorted(free)
    A=sparse.vstack(rows).tocsr()
    print(f"n={n} r={r} vars={N} free={len(free)} edges={len(edges)} cons={A.shape[0]} FF={ff(n,r)}",flush=True)
    t0=time.time()
    res=milp(-np.ones(N),integrality=np.ones(N),bounds=Bounds(0,1),
        constraints=LinearConstraint(A,-np.inf,np.array(ubs,dtype=float)),
        options={'time_limit':tlimit,'mip_rel_gap':0})
    val=int(round(-res.fun))+len(free) if res.fun is not None else None
    print(f"n={n} r={r} T={val} FF={ff(n,r)} status={res.status} dual={getattr(res,'mip_dual_bound',None)} time={time.time()-t0:.1f}",flush=True)
    fam=None
    if res.x is not None and res.status==0:
        fam=sorted(free+[subs[i] for i in range(N) if res.x[i]>0.5])
        assert len(fam)==val
        EXACT[(n,r)]=val
    return val,fam

if __name__=='__main__':
    seed()
    jobs=[tuple(map(int,a.split(','))) for a in sys.argv[1:]]
    needed=set()
    for n,r in jobs:
        for nn in range(2,n+1):
            for rr in range(2,r+1):
                if rr<nn: needed.add((nn,rr))
    out={}
    for n,r in sorted(needed):
        val,fam=solve(n,r)
        out[f"{n},{r}"]={"T":val,"FF":ff(n,r),"family":fam}
        json.dump(out,open('results703b.json','w'),indent=1)
    print({k:(v['T'],v['FF']) for k,v in out.items()})
