"""Shared recipes and wire format only; no graph decision algorithm."""
import json, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
class Meter:
    def __init__(self): self.v={k:0 for k in ('query_rows','report_rows','labels','graph_ops','transitions','parser_rows','pair_ops','prefix_layers','path_symbols')}
    def add(self,k,n=1): self.v[k]+=n
M=Meter()
def js(x): return json.dumps(x,sort_keys=True,separators=(',',':'))
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def specs(core=False,small=False):
    out=[]
    for n in (3,4):
        for law in ('CY','SO'):
            for gi in range(81):
                for q in range(2):
                    for p in range(n):
                        for z in range(n):
                            out.append(dict(id=f'T/{n}/{law}/{gi}/{q}/{p}/{z}',n=n,a=2,law=law,gi=gi,q=q,p=p,z=z,scope='tiny'))
    if small:
        wanted=['T/3/CY/40/0/0/1','T/3/SO/40/0/0/2','T/3/CY/1/0/0/1','T/3/SO/1/0/0/1','T/3/SO/1/0/0/2','T/3/CY/0/0/0/0','T/3/CY/0/1/0/0','T/3/CY/2/0/0/0','T/3/CY/1/1/1/1','T/3/CY/40/1/2/0','T/3/SO/1/0/2/1','T/3/CY/1/0/2/1']
        by={s['id']:s for s in out}; return [by[i] for i in wanted]
    if core: return out
    for a in (27,30):
        for law in ('CY','SO'):
            for gi,m in (('U',1),('ALT',2),('NO00',2)):
                for q in range(m):
                    for z in (0,1,a): out.append(dict(id=f'N/{a}/{law}/{gi}/{q}/{z}',n=83,a=a,law=law,gi=gi,q=q,p=0,z=z,scope='native'))
    return out

def render(rows,summary,decision,stage):
    lines=['# Grammar occupancy catalogue','',f'Stage: {stage}','',f'Decision: {decision}','',f'Summary: {js(summary)}','','Every tagged query, including empty and unchanged records:','','| ID | Status | Bound | Full physical and certificate record |','|---|---|---:|---|']
    for r in rows:
        lines.append(f"| {r['spec']['id']} | {r['status']} | {js(r['bound'])} | {js(r)} |")
        M.add('report_rows')
    return '\n'.join(lines)+'\n'
def parse(text):
    lines=text.splitlines(); rows=[]; summary=None; decision=None; stage=None
    for line in lines:
        if line.startswith('Stage: '): stage=line[7:]
        elif line.startswith('Decision: '): decision=line[10:]
        elif line.startswith('Summary: '): summary=json.loads(line[9:])
        elif line.startswith('| ') and not line.startswith('| ID'):
            cols=line.split('|')
            if len(cols)!=6: raise ValueError('BAD_REPORT_ROW')
            r=json.loads(cols[4]); M.add('parser_rows')
            if [cols[1].strip(),cols[2].strip(),json.loads(cols[3])]!=[r['spec']['id'],r['status'],r['bound']]: raise ValueError('REPORT_COLUMNS')
            rows.append(r)
    if summary is None or decision is None or stage is None: raise ValueError('MISSING_REPORT_HEADER')
    return rows,summary,decision,stage

def summarize(rows):
    from collections import Counter
    return dict(rows=len(rows),statuses=dict(sorted(Counter(r['status'] for r in rows).items())),bounds=dict(sorted(Counter(str(r['bound']) for r in rows if r['bound'] is not None).items())),unreachable=sum(not r['reset_reachable'] for r in rows),no_nonempty=sum(r['finite_tag']=='NO_NONEMPTY' for r in rows),zero_edge=sum(not r['edges'] for r in rows))
def manifest(out):
    return {p.name:dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(out.iterdir()) if p.is_file() and p.name!='SEAL.json'}
