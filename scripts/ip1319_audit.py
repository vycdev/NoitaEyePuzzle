"""Independent deterministic replay and preservation checks for IDPRIOR."""
from ip1319_common import *
import numpy as np
def native_patch_check():
    original=(ROOT/'scripts/tq1283_search.cpp').read_text();copy=(ROOT/'scripts/ip1319_search.cpp').read_text()
    copy=copy.replace('#include <cstdio>\n#include <cstdlib>','#include <cstdio>')
    copy=copy.replace('// Only the unary identity move prior differs from tq1283. The legal\n// candidates, enumeration, assignment, tie handling, and annealer are unchanged.\nint roundsoft(const string&input,const string&output){\n const char* prior=getenv("IP1319_IDENTITY_PENALTY");\n const double identity_penalty=prior?stod(prior):0.;','int roundsoft(const string&input,const string&output){')
    copy=copy.replace('double score=base-(sites.empty()?identity_penalty:0.);','double score=base;')
    assert copy==original,'UNEXPECTED_NATIVE_CHANGE'
def power_replay():
    result=read(R/'POWER.json');proto=read(R/'POWER_PROTOCOL.json');assert dt.datetime.fromisoformat(proto['frozen_utc'])<dt.datetime.fromisoformat(next(json.loads(l)['utc'] for l in (R/'STAGES.jsonl').read_text().splitlines() if json.loads(l)['stage']=='stage1_complete'))
    for row in proto['code_pins']:assert pin(ROOT/row['path'])==row
    gaps=range(4,41,3);records=result['records'];physical_chars=0
    for record,seal in zip(records,result['bulk']):
        path=ROOT/seal['path'];assert pin(path)==seal;p=read(path);ct=p['ciphertext']
        # Independent explicit prefix-signature event set. One observation is
        # retained per distinct reset history through the second endpoint.
        events=set()
        for row in ct:
            for d in gaps:
                for t in range(len(row)-d):
                    if row[t]==row[t+d]:events.add((d,tuple(row[:t+d+1])))
        assert -len(events)==record['score']
        key=dict(q=p['q'],T=p['T']);assert identities(key)==record['identities']
        # Same physical push implementation used by known-key43 controls.
        # Save physical under another binding because the power module has its
        # own83-card helper signature.
        assert physical(p['plaintext'],key,83)==ct
        assert decrypt(ct,key,83)==p['plaintext']
        physical_chars+=sum(map(len,ct))
    powers=[]
    for language in ('en','fi'):
        pairs=[]
        for i in range(10):
            rr={r['identities']:r for r in records if r['language']==language and r['pair']==i};pairs.append(rr[9]['score']>rr[1]['score'])
        powers.append(sum(pairs))
    assert powers==[p['correct'] for p in result['power']]
    for interval in result['intervals']:
        vals=[r['score'] for r in records if r['language']==interval['language'] and r['identities']==interval['identities']]
        assert vals==interval['scores'] and list(np.quantile(vals,[.05,.95]))==interval['central90']
    if result['eye'] is not None:
        # Never reopen or recompute Eye measurement: check arithmetic from the
        # single committed measurement receipt only.
        eye=result['eye'];assert sum(eye['by_gap'].values())==eye['forbidden_returns']==-eye['score']
        support=[r for r in result['intervals'] if r['central90'][0]<=eye['score']<=r['central90'][1]];assert support==eye['coverage']
    return dict(packets=len(records),physical_characters=physical_chars,independent_prefix_event_replay=True,power=powers,single_eye_receipt_arithmetic_only=True)
def audit():
    clock('audit_before');native_patch_check();power=power_replay()
    historical={p['path']:p for p in read(ROOT/'results/tctime43_1315_20261111/BULK_MANIFEST.json')['files']}
    originals=[ROOT/f'generated/tt1315/{role}/p43_{lang}_75.json' for role in ('inputs','answers') for lang in ('en','fi')]+[ROOT/f'generated/tt1315/lm_{lang}.{ext}' for lang in ('en','fi') for ext in ('bin','npz')]+[ROOT/f'generated/tt1315/outputs/en_seed1_seg1.{ext}' for ext in ('soft.txt','warm')]
    for path in originals:assert pin(path)==historical[str(path.relative_to(ROOT))]
    dump('RESTORATION_PINS',dict(source_cache=[pin(p) for p in originals],own_stage0_pins_unchanged=True,checked_utc=utc(),scope='Post-run integrity audit against committed1315 bulk manifest, not a new selection.'))
    for row in read(R/'STAGE0.json')['inputs']+read(R/'STAGE0.json')['answers']+read(R/'STAGE0.json')['LM']:assert pin(ROOT/row['path'])==row
    from ip1319_decode import grade
    d=read(R/'DECODE.json');assert d['complete'];rows=[]
    protocol=read(R/'DECODE_PROTOCOL.json')
    for p in protocol['pins']:assert pin(ROOT/p['path'])==p
    assert pin(G/'search')==protocol['binary']
    for row in d['rows']:
        tag=row['tag'];op=G/f'outputs/{tag}.json';assert pin(op)==read(R/('SEAL_'+tag+'.json'))['output']
        p=read(G/f'inputs/p43_{row["language"]}_75.json');ans=read(G/f'answers/p43_{row["language"]}_75.json');out=read(op)
        g=grade(p,ans,out)
        for key,value in g.items():assert row[key]==value,key
        warm=warmkey(op.with_suffix('.warm'),43);assert keycounts(warm,ans)==row['start'] and identities(warm)<=row['k']
        rows.append(dict(tag=tag,characters=g['characters'],certificate=g['certificate'],native_scores_replayed=True,start_cap_verified=True))
    events=[json.loads(l) for l in (R/'CHILDREN.jsonl').read_text().splitlines()];active={};failures=[];maxnative=0
    for e in events:
        if e['event']=='launch':active[e['pid']]=e
        else:
            assert e['pid'] in active;active.pop(e['pid'])
            if e['returncode']:failures.append(e)
        # Waiting Python harness ancestors are not additional numerical workers.
        maxnative=max(maxnative,sum(not e['tag'].startswith('call_') for e in active.values()))
    assert not active and maxnative<=1
    assert all(e['tag']=='compile' and e['returncode']==1 for e in failures)
    dump('AUDIT',dict(status='PASS',power=power,decode=rows,all_children_reaped=True,max_numerical_workers=maxnative,failed_bootstrap_children=failures,native_only_unary_prior_change=True,protocol_pins_preserved=True,no_eye_key_fit=True,owner_gate_credit=0))
    files=sorted(p for p in G.rglob('*') if p.is_file() and not any(x in p.parts for x in ('cache','tmp')))
    for p in files:assert subprocess.run(['git','check-ignore','--quiet',str(p.relative_to(ROOT))]).returncode==0
    dump('BULK_MANIFEST',dict(files=[pin(p) for p in files],regenerate=[PY+' -B scripts/ip1319_stage0.py',PY+' -B scripts/ip1319_power.py',PY+' -B scripts/ip1319_decode.py freeze',PY+' -B scripts/ip1319_decode.py pilot',PY+' -B scripts/ip1319_audit.py'],dependencies='Python3.12,numpy,scipy,clang++; numerical threads1; four source bodies from pinned1279 corpus; authorized43-card dev packets/tables from1315 local cache, restorable from1292 lane2 read only',seeds='Power131900000+1000*language_index+pair; keys+10000000. DecodeEN1315001,1315002; ceiling1315001; FI1315004',scope='Reused development cases, no fresh owner-gate validation. No private or unrelated inputs. Task writes repository local.'))
    checkpoint('audit_complete')
if __name__=='__main__':audit()
