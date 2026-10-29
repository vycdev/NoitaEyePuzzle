"""Post-result verification only: independent source-support/root certificates.

No new plants, alternatives, model changes or regrading. Rehearse on the
saved170 fixture, seal this helper, then replay existing212 packets only.
"""
from common import *
import collections, csv, itertools, platform
import numpy as np

def motifs(p,pt):
    opens=[0]*9
    for (i,j),v in zip(itertools.combinations(range(9),2),p['prefix']):opens[i]=max(opens[i],v);opens[j]=max(opens[j],v)
    result=[]
    for L in range(p['motif_min'],p['motif_max']+1):
        for s in range(opens[1]+1,len(pt[1])-L-p['motif_offsets'][0]+1):
            a=pt[1][s:s+L]
            if a!=pt[1][s+p['motif_offsets'][0]:s+p['motif_offsets'][0]+L]:continue
            for t in range(opens[2]+1,len(pt[2])-L-p['motif_offsets'][1]+1):
                if a==pt[2][t:t+L]==pt[2][t+p['motif_offsets'][1]:t+p['motif_offsets'][1]+L]:result.append([L,s,t])
    return result

def decoded(key,ct):
    out=[];read=key['read'];n=key['n'];inverses=[[U.index(p) for p in range(n)] for U in key['actions']]
    for body in ct:
        pos=list(range(n));pt=[]
        for label in body:
            site=pos[label]
            if site not in read:return None
            a=read.index(site);pt.append(a);pos=[inverses[a][p] for p in pos]
        out.append(pt)
    return out

def root(key,ct):
    legal=complete=0
    for a,j in itertools.product(range(key['a']),range(key['m'])):
        for pair in itertools.combinations(range(key['n']),2):
            if set(pair)==set(key['pairs'][a][j]):continue
            ps=[row.copy() for row in key['pairs']];ps[a]=[list(v) for v in ps[a]];ps[a][j]=list(pair)
            U=key['S'].copy()
            for x,y in ps[a]:U[x],U[y]=U[y],U[x]
            if key['read'][a] in [U[x] for x in key['read']]:continue
            legal+=1;actions=key['actions'].copy();actions[a]=U
            candidate={**key,'pairs':ps,'actions':actions}
            if decoded(candidate,ct) is not None:complete+=1
    return dict(legal_replacements=legal,complete_replacements=complete)

def main():
    clock('before_post_result_support_audit');verify_seal()
    packet=json.loads((HIST/'generated/calibration/input_170000102.json').read_text());ans=json.loads((HIST/'generated/calibration/answer_170000102.json').read_text())
    assert decoded(ans['key'],packet['ciphertext'])==ans['plaintext']
    assert motifs(packet['params'],ans['plaintext'])
    fixture=root(ans['key'],packet['ciphertext']);assert fixture['complete_replacements']==80
    # All helper branches are fixture-tested before its own receipt seal.
    bad=[row.copy() for row in ans['plaintext']]
    for i in (1,2):bad[i]=list(range(len(bad[i])))
    assert not motifs(packet['params'],bad)
    save('SUPPORT_AUDIT_SEAL.json',dict(path='support_audit.py',sha256=digest(ROOT/'support_audit.py'),post_result_verification_only=True,fixture_pass=True,fixture_complete_neighbors=80,checkpoint=clock('support_helper_sealed_after_fixture')))
    margin=load('STAGE3_MARGIN.json');rows=[];score_rows=[]
    for r in margin['cases']:
        x=load(f"generated/case_{r['id']}.json");rs=root(x['key'],x['ciphertext']);assert rs['complete_replacements']==r['complete_single_factor_root_neighbors']
        mm=motifs(x['params'],x['truth']);rows.append(dict(id=r['id'],a=r['a'],kind=r['kind'],required_motif_placements=len(mm),motif_absence_certifies_zero157_mass=not mm,**rs))
        for q in x['alternatives']:
            score_rows.append(dict(case=r['id'],a=r['a'],kind=r['kind'],class_sha256=q['class_sha256'],walk_length=q['walk_length'],hamming=q['hamming'],base=q['base'],plus=q['plus'],base_gap=q['base_gap'],plus_gap=q['plus_gap'],lm_gap=q['lm_gap']))
    with (ROOT/'WRONG_CLASS_SCORES.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(score_rows[0]));w.writeheader();w.writerows(score_rows)
    save('SUPPORT_AUDIT.json',dict(post_result_verification_only=True,cases=rows,zero157_mass_certified_by_motif_absence=sum(r['motif_absence_certifies_zero157_mass'] for r in rows),all_root_counts_independently_match=True,score_rows=len(score_rows),checkpoint=clock('support_audit_checkpoint')))
    save('ENVIRONMENT.json',dict(python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),thread_limits={n:os.environ[n] for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS')},operations='NumPy indexing/counting/reductions, no BLAS matrix operations; all child commands run sequentially.',priority='nice10 rejected by sandbox setpriority; no settings altered'))
    print(json.dumps(load('SUPPORT_AUDIT.json')))
if __name__=='__main__':main()
