"""Shared canonical formatting only; scientific routes remain separate."""
import json, hashlib, csv, io
from pathlib import Path
LABEL='PROBE_CERTIFICATE_COMPLETE;SOURCE_RELATIVE_ONLY'
CLAIM='TARGET_PC_ONLY'

def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':'))

def metrics(o):
    rs=o['rows']; n=len(o['T']); rev=o['reversible']
    c={'combinations':1,'rows':len(rs),'joint':0,'unreachable_pairs':0,'empty_nonempty_language':0,
       'u_equal':0,'r_equal':0,'aliases':0,'reset_aliases':0,'relative_mergers':0,'silent_relative_mergers':0,
       'universal_mergers':0,'reset_universal_mergers':0,'reversible_rows':len(rs) if rev else 0,
       'reversible_relative_mergers':0,'reversible_universal_mergers':0,'target_pc_cancel_failures':0,
       'full_pc_fibres':sum(o['pc']),'reset_pc_fibres':sum(o['pc_reset']),
       'padding_fibres':sum(bool(a) for a in o['padding']),'padding_theorem_failures':0}
    for r in rs:
        c['joint']+=r['joint']; c['unreachable_pairs']+=not r['joint']; c['empty_nonempty_language']+=not r['nonempty']
        c['u_equal']+=r['u']; c['r_equal']+=r['r']; alias=r['r'] and not r['u']
        c['aliases']+=alias; c['reset_aliases']+=alias and r['joint']
        merger='w' in r['m']; um='w' in r['um']
        c['relative_mergers']+=merger; c['silent_relative_mergers']+='w' in r['sm']
        c['universal_mergers']+=um; c['reset_universal_mergers']+=um and r['joint']
        c['reversible_relative_mergers']+=rev and merger; c['reversible_universal_mergers']+=rev and um
        c['padding_theorem_failures']+=rev and bool(o['padding'][r['g']]) and alias
        if rev and merger:
            g=r['g']
            for a in r['m']['w']: g=o['G'][g][a]
            c['target_pc_cancel_failures']+=o['pc'][g]
    return c

def render(objects,root,label=LABEL,claim=CLAIM):
    root=Path(root); root.mkdir(parents=True,exist_ok=True)
    totals={}; groups={}; report=[]; hashes=hashlib.sha256(); rows=0
    with (root/'SEMANTIC.jsonl').open('w') as f:
        for o in objects:
            line=canonical(o)+'\n'; f.write(line); hashes.update(line.encode()); rows+=len(o['rows'])
            c=metrics(o); group='stress' if o['id'].startswith('S') else 'reference'
            for target in (totals,groups.setdefault(group,{})):
                for k,v in c.items(): target[k]=target.get(k,0)+v
            report.append([o['id'],o['gid'],str(len(o['rows'])),str(c['joint']),str(c['aliases']),str(c['relative_mergers']),str(c['universal_mergers']),canonical(o['pc']),canonical(o['pc_reset']),canonical(o['padding'])])
    decision={'label':label,'claim':claim,'totals':totals,'groups':groups,'semantic_sha256':hashes.hexdigest()}
    (root/'DECISION.json').write_text(canonical(decision)+'\n')
    out=io.StringIO(); w=csv.writer(out,delimiter='\t',lineterminator='\n')
    w.writerow(['label',label]); w.writerow(['claim',claim]); w.writerow(['counts',canonical(totals)])
    w.writerow(['machine','grammar','rows','joint','aliases','relative_mergers','universal_mergers','full_pc','reset_pc','padding'])
    w.writerows(report); (root/'REPORT.tsv').write_text(out.getvalue())
    return decision

def parse_report(path):
    with Path(path).open() as f: rows=list(csv.reader(f,delimiter='\t'))
    assert rows[0][0]=='label' and rows[1][0]=='claim' and rows[2][0]=='counts'
    assert rows[3]==['machine','grammar','rows','joint','aliases','relative_mergers','universal_mergers','full_pc','reset_pc','padding']
    assert all(len(r)==10 for r in rows[4:])
    return rows[0][1],rows[1][1],json.loads(rows[2][1]),rows[4:]

def seal(root):
    root=Path(root)
    return {name:{'bytes':(root/name).stat().st_size,'sha256':hashlib.sha256((root/name).read_bytes()).hexdigest()} for name in ('SEMANTIC.jsonl','DECISION.json','REPORT.tsv')}

def compare(expected,actual):
    # Independent B expectations are sealed before this is invoked. Streaming
    # full byte comparison includes every semantic row and every report line.
    a,b=Path(expected),Path(actual)
    for root in (a,b):
        label,claim,totals,lines=parse_report(root/'REPORT.tsv')
        decision=json.loads((root/'DECISION.json').read_text())
        assert label==LABEL and claim==CLAIM
        assert (label,claim,totals)==(decision['label'],decision['claim'],decision['totals'])
        assert sum(int(r[2]) for r in lines)==totals['rows']
        assert len(lines)==totals['combinations']
    for name in ('SEMANTIC.jsonl','DECISION.json','REPORT.tsv'):
        with (a/name).open('rb') as x,(b/name).open('rb') as y:
            while True:
                aa=x.read(1024*1024); bb=y.read(1024*1024)
                assert aa==bb, 'independent consumer mismatch: '+name
                if not aa: break
    return seal(a)
