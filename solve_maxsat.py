import sys,time,json
sys.path.insert(0,'/tmp/work-h3/pylibs')
from pysat.examples.rc2 import RC2
from pysat.formula import WCNF

def solve(n,r):
    free=[s for s in range(1<<n) if bin(s).count('1')<r or s==(1<<n)-1]
    subs=[s for s in range(1<<n) if bin(s).count('1')>r and s!=(1<<n)-1]
    idx={s:i+1 for i,s in enumerate(subs)}
    w=WCNF()
    ne=0
    for i,a in enumerate(subs):
        for b in subs[i+1:]:
            if bin(a&b).count('1')==r:
                w.append([-idx[a],-idx[b]]);ne+=1
    for s in subs: w.append([idx[s]],weight=1)
    print(f"n={n} r={r} vars={len(subs)} free={len(free)} edges={ne}",flush=True)
    t0=time.time()
    with RC2(w) as rc2:
        model=set(rc2.compute())
        fam=sorted(free+[s for s in subs if idx[s] in model])
        print(f"T({n},{r})={len(fam)} cost={rc2.cost} time={time.time()-t0:.1f}",flush=True)
        json.dump({"n":n,"r":r,"T":len(fam),"family":fam},open(f'maxsat703_n{n}_r{r}.json','w'))

if __name__=='__main__':
    solve(int(sys.argv[1]),int(sys.argv[2]))
