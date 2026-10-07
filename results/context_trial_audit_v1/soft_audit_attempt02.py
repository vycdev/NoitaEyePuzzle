#!/usr/bin/env python3
"""Independent score and physical-recency audit of corrected soft runs."""
from __future__ import annotations
import hashlib, json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
CASE_DIR = ROOT / "results/context_search_trial_v1"
SOFT_DIR = CASE_DIR / "soft_attempt02"
WEIGHTS = {
    26: ROOT / "results/recency_language_trial_v1/case_01.weights.txt",
    29: ROOT / "results/recency_language_trial_v1/case_02.weights.txt",
}

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def weight_table(path):
    # Files are flat whitespace-delimited natural-log tetragram weights.
    return [float(v) for v in path.read_text(encoding='ascii').split()]

def quad_sum(bodies, mapping, vocab, weights):
    total=0.0; windows=0
    for body in bodies:
        decoded=[mapping[label] for label in body]
        for i in range(3,len(decoded)):
            a,b,c,d=decoded[i-3:i+1]
            idx=((a*vocab+b)*vocab+c)*vocab+d
            total += weights[idx]
            windows += 1
    return total,windows

def physical(bodies,mapping):
    violations=0
    for body in bodies:
        last={}
        for label in body:
            p=mapping[label]
            if last.get(p)==label: violations+=1
            last[p]=label
    return violations

def inspect_map(row, bodies, vocab, weights):
    snap=row['snapshot'] if 'snapshot' in row else row
    m=snap['map']; assert len(m)==83 and all(type(x) is int and 0<=x<vocab for x in m)
    q,n=quad_sum(bodies,m,vocab,weights)
    viol=physical(bodies,m)
    return {'map':m,'saved_quad_sum':snap.get('quad_sum'),
            'independent_quad_sum':q,'quad_abs_diff':abs(q-snap['quad_sum']),
            'windows':n,'saved_violation_count':row.get('violation_count'),
            'independent_violation_count':viol,'independent_legal':viol==0,
            'saved_score':snap.get('score'),'restart':row.get('restart'),
            'proposal':row.get('proposal')}

def main():
    started=load(SOFT_DIR/'SOFT_STARTED.json')
    reports={'format':'independent-soft-native-audit-v1','fixture_sha256':started['expected_fixture_sha256'],'cases':[]}
    for lang,vocab,path in [('en',26,WEIGHTS[26]),('fi',29,WEIGHTS[29])]:
        declared=started['pins'][f'results/recency_language_trial_v1/case_{1 if lang=="en" else 2:02}.weights.txt']
        got=digest(path)
        if got!=declared: raise SystemExit(f'{lang} weights hash mismatch {got}')
        reports.setdefault('weights',{})[lang]={'path':str(path.relative_to(ROOT)),'sha256':got,'vocab':vocab}
    # Read only numeric body labels, trained weight table, and saved soft/baseline results.
    for i in range(1,5):
        cid=f'case_{i:02d}'; inp=load(CASE_DIR/f'context_input_{cid}.json')
        vocab=len(inp['alphabet']); assert vocab in (26,29)
        bodies=inp['ciphertext_bodies']; assert len(bodies)==8 and sum(map(len,bodies))==914
        model=WEIGHTS[vocab]; w=weight_table(model); assert len(w)==vocab**4
        softwrap=load(SOFT_DIR/f'soft_{cid}.json'); base=load(CASE_DIR/f'baseline_{cid}.json')
        if softwrap.get('status')!='complete' or softwrap.get('returncode')!=0:
            raise ValueError(f'{cid}: soft run not successful')
        if softwrap['stdin_sha256']!=base['stdin_sha256']:
            raise ValueError(f'{cid}: soft/baseline stdin SHA mismatch')
        cand=softwrap['candidate']; checks=[]
        # Every serialized map is audited, including top-level summary, both
        # reported best records, and each restart's available channels.
        rows=[('candidate.map',{'snapshot':{'map':cand['map'],'quad_sum':cand['train_quad_sum'],'score':cand['train_score']},'violation_count':None})]
        for mode in ('unconstrained_best','legal_best'):
            if cand.get(mode) is not None: rows.append((mode,cand[mode]))
        for rr in cand['restart_results']:
            for mode in ('unconstrained','legal'):
                if rr.get(mode) is not None:
                    rows.append((f"restart_{rr['restart']}.{mode}",rr[mode]))
        for tag,row in rows:
            record=inspect_map(row,bodies,vocab,w)
            record['record_id']=tag
            checks.append(record)
        restart_records=cand['restart_results']
        unrestricted=[r['unconstrained'] for r in restart_records if r.get('unconstrained')]
        legal=[r['legal'] for r in restart_records if r.get('legal')]
        sortkey=lambda r:(-r['snapshot']['score'],r.get('restart',10**9),r.get('proposal',10**9),tuple(r['snapshot']['map']))
        best_u=min(unrestricted,key=sortkey) if unrestricted else None
        best_l=min(legal,key=sortkey) if legal else None
        summary_u=cand.get('unconstrained_best'); summary_l=cand.get('legal_best')
        eq=lambda a,b: a is None and b is None or a is not None and b is not None and a['snapshot']['map']==b['snapshot']['map'] and a['snapshot']['score']==b['snapshot']['score']
        reports['cases'].append({'case_id':cid,'alphabet_size':vocab,
            'soft_stdin_sha256':softwrap['stdin_sha256'],'baseline_stdin_sha256':base['stdin_sha256'],
            'body_count':len(bodies),'event_count':sum(map(len,bodies)),
            'restart_count':len(restart_records),'proposals_per_restart':cand.get('proposals_per_restart'),
            'proposals_completed':cand.get('proposals_completed'),
            'map_checks':checks,'max_quad_abs_diff':max((r['quad_abs_diff'] for r in checks),default=0),
            'physical_count_mismatches':[r['record_id'] for r in checks if r['saved_violation_count'] is not None and r['saved_violation_count']!=r['independent_violation_count']],
            'reported_best_unrestricted_matches_restart_extremum':eq(summary_u,best_u),
            'reported_best_legal_matches_restart_extremum':eq(summary_l,best_l),
            'best_unrestricted_restart':inspect_map(best_u,bodies,vocab,w) if best_u else None,
            'best_legal_restart':inspect_map(best_l,bodies,vocab,w) if best_l else None})
    out=OUT/'SOFT_AUDIT_RESULT_attempt02.json'
    out.write_text(json.dumps(reports,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(out)

if __name__=='__main__': main()
