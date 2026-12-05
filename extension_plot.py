"""Generate V1 charts and Markdown tables from benchmark CSV."""
import csv
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

p=Path('results')
rows=list(csv.DictReader((p/'extension.csv').open()))
labels=[r['case'].replace('rotate_','').replace('_',' / ') for r in rows]
x=np.arange(len(rows))
for name,title,unit,keys in [('runtime','Median runtime','Milliseconds',('baseline_ms','extended_ms')),('memory','Peak traced Python memory','KiB',('baseline_peak_kib','extended_peak_kib')),('cost','Edit operation cost','Operations',('distance','extended_cost')),('accuracy','Move detection accuracy','Percent',('precision_pct','recall_pct','f1_pct'))]:
    fig,ax=plt.subplots(figsize=(12,6))
    names=['Myers','V1'] if name!='accuracy' else ['Precision','Recall','F1']
    width=.8/len(keys)
    for i,(key,label) in enumerate(zip(keys,names)):
        vals=[float(r[key]) if r[key] else np.nan for r in rows]
        ax.bar(x+(i-(len(keys)-1)/2)*width,vals,width,label=label)
    ax.set_xticks(x,labels,rotation=55,ha='right'); ax.set_ylabel(unit); ax.set_title(title+' — Myers extension V1'); ax.legend(); ax.grid(axis='y',alpha=.25)
    if name=='accuracy':
        ax.set_ylim(0,110); ax.text(.01,.98,'Missing bars = undefined metric; zero values have zero height.',transform=ax.transAxes,va='top',fontsize=9)
    if name in ('runtime','memory'): ax.set_yscale('log'); ax.set_ylabel(unit+' (log scale)')
    fig.tight_layout(); fig.savefig(p/f'extension_{name}.png',dpi=180); plt.close(fig)

def fmt(r,k):
    return f'{float(r[k]):.3f}' if r[k] else 'N/A'
with (p/'extension_tables.md').open('w') as f:
    for title,keys,headers in [('Runtime and memory',['baseline_ms','extended_ms','baseline_peak_kib','extended_peak_kib'],['Myers ms','V1 ms','Myers KiB','V1 KiB']),('Accuracy and operation cost',['expected_moves','detected_moves','precision_pct','recall_pct','f1_pct','distance','extended_cost','reduction_pct'],['Expected','Detected','Precision %','Recall %','F1 %','Myers cost','V1 cost','Reduction %'])]:
        f.write(f'## {title}\n\n| Case | '+' | '.join(headers)+' |\n|---|'+'---:|'*len(keys)+'\n')
        for r in rows: f.write('| '+r['case']+' | '+' | '.join(fmt(r,k) for k in keys)+' |\n')
        f.write('\n')
