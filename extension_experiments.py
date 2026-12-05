"""Reproducible V1 benchmarks. Run from the project directory."""
import csv
import statistics
import time
import tracemalloc
from pathlib import Path
from algorithms import myers_script
from extension import extended_myers, extended_cost, Move, rebuild


def measure(fn, a, b, repeats=20):
    fn(a,b)
    times=[]
    for _ in range(repeats):
        start=time.perf_counter()
        result=fn(a,b)
        times.append((time.perf_counter()-start)*1000)
    tracemalloc.start()
    try:
        fn(a,b)
        _,peak=tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return result,statistics.median(times),peak/1024


def cases():
    for n in (100,1000,5000):
        for k in (0,2,5,20,50) if n==5000 else (0,2,5,20):
            a=[f'line_{i}\n' for i in range(n)]
            yield f'rotate_{n}_{k}',a,a[k:]+a[:k],[(0,n-k,tuple(a[:k]))] if k else []
    a=list(range(1000))
    for count in (2,3,4):
        starts=[100*i for i in range(count)]
        moved=[x for s in starts for x in a[s:s+5]]
        b=[x for x in a if x not in moved]
        # Separate moved blocks by retained anchors, avoiding merged insertion runs.
        for i,s in enumerate(starts):
            pos=b.index(900+i*10)
            b[pos:pos]=a[s:s+5]
        yield f'multiple_{count}',a,b,[(s,b.index(s),tuple(a[s:s+5])) for s in starts]
    a=list(range(100)); b=a.copy(); b[40:43]=[-1,-2,-3]
    yield 'ordinary_edits',a,b,[]
    a=list(range(100)); b=a[5:]+a[:5]+[-1]
    yield 'unequal_boundaries',a,b,[(0,95,tuple(a[:5]))]
    a=['x','y']+list(range(100))+['x','y']; b=a[2:52]+a[:2]+a[52:]
    yield 'duplicate_block',a,b,[(0,50,tuple(a[:2]))]
    a=Path('examples/old.py').read_text().splitlines(keepends=True)
    b=Path('examples/new.py').read_text().splitlines(keepends=True)
    yield 'real_python',a,b,[(213,270,tuple(a[213:223])),(224,281,tuple(a[224:245]))]


def main():
    rows=[]
    for name,a,b,truth in cases():
        (d,_),bt,bm=measure(myers_script,a,b)
        (ed,ops),et,em=measure(extended_myers,a,b)
        assert d==ed and rebuild(ops)==(a,b)
        found=[(x.old,x.new,x.items) for x in ops if isinstance(x,Move)]
        tp=sum(x in truth for x in found)
        cost=extended_cost(ops)
        rows.append(dict(case=name,old_length=len(a),new_length=len(b),expected_moves=len(truth),detected_moves=len(found),tp=tp,fp=len(found)-tp,fn=len(truth)-tp,precision_pct=100*tp/len(found) if found else '',recall_pct=100*tp/len(truth) if truth else '',f1_pct=200*tp/(len(found)+len(truth)) if found or truth else '',baseline_ms=bt,extended_ms=et,baseline_peak_kib=bm,extended_peak_kib=em,distance=d,extended_cost=cost,reduction_pct=100*(d-cost)/d if d else ''))
    path=Path('results/extension.csv'); path.parent.mkdir(exist_ok=True)
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f'Wrote {len(rows)} cases to {path}')

if __name__=='__main__': main()
