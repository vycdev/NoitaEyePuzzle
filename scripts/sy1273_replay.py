"""Input-only seed regeneration and exact integer audit, no solver refit.

Missing public source bodies are restored only inside generated/sy1273 with
--fetch-sources. Historical step storage is always read-only.
"""
from sy1273_common import *
import html, urllib.request, unicodedata

def regenerate():
    ns=dict(globals());ns.update(rules().__dict__)
    defs('scripts/nh1266_restore.py',{'source_body','corpus_for'},ns)
    ns['corpus']=ns['corpus_for']('results/tchorizon_1266_20261110/SOURCES1266.json')
    ns['V']=[(7,97),(8,95)]
    defs('scripts/rj1224_models.py',{'trace','inverse','union_source'},ns)
    defs('scripts/tc1245_model.py',{'skeleton','plant'},ns)
    packets={};rows=[]
    catalog=read(ROOT/'results/tchorizon_1266_20261110/INPUTS_pilot26.json')['cases']
    for c in catalog:
        if c['type']!='plant':continue
        p,ans=ns['plant'](c['language'],c['seed'],role='pilot',kind='S3')
        p.update(crib=ans['plaintext'],fixed_actions={'0':ans['T'][0]},cap=600,engine='matrix',fold_words=True)
        packets[c['tag']]=p
    for c in catalog:
        if c['type']=='shuffle':
            p=packets[c['tag'].removesuffix('_shuffle')];text=[rr[:] for rr in p['crib']]
            rng=random.Random(c['seed']+10000)
            for rr in text:rng.shuffle(rr)
            packets[c['tag']]=dict(p,crib=text,copies=[])
    cases=read(R/'INPUTS1273.json')['cases'];m=rules()
    for c in cases:
        if c['type']=='free':
            p=next(packets[x['tag']] for x in cases if x['type']=='plant' and x['language']==c['language'])
            rng=random.Random(c['seed']);rs=m.banks(83,27);q=list(range(83));rng.shuffle(q);T=[list(range(83))]
            for a in range(1,27):
                while True:
                    row=list(range(83));rng.shuffle(row)
                    if m.defect(row)%2==0 and all((row[r]+1)%83!=rs[a] for r in rs):break
                T.append(row)
            packets[c['tag']]=dict(p,ciphertext=m.physical(p['crib'],T,q),fixed_actions={'0':list(range(83))})
        p=packets[c['tag']];encoded=(json.dumps(p,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode()
        assert sha(encoded)==c['input']['sha256'],('REGEN_MISMATCH',c['tag'])
        dest=ROOT/c['input']['path'];assert dest.is_relative_to(G/'inputs')
        if dest.exists():assert pin(dest)==c['input']
        else:write(dest,p)
        rows.append(c['tag'])
    return rows

def main():
    if '--inputs-only' in sys.argv:
        print('REGENERATED',regenerate(),flush=True)
        return
    clock('replay_start',True);inputs=regenerate();rows=[]
    for x in read(R/'PINS1273.json')['pins']:assert sha((ROOT/x['path']).read_bytes())==x['sha256']
    for x in read(R/'FREEZE1273.json')['code']:assert pin(ROOT/x['path'])==x
    for r in read(R/'SEAL1273.json')['rows']:
        assert pin(ROOT/r['output']['path'])==r['output'] and r['reaped']
        p=read(G/'inputs'/(r['tag']+'.json'));o=read(ROOT/r['output']['path']);pi=o['pi'];offsets=o['offsets']
        assert sorted(pi)==list(range(83)) and pi[0]==0 and len(set(offsets))==27
        score=sum((pi[y]-offsets[a]-t)%83==0 for text,ct in zip(p['crib'],p['ciphertext']) for t,(a,y) in enumerate(zip(text,ct)))
        assert score==o['score'] and o['upper_bound']>=score
        if o['objective'] is not None:assert score==o['objective']
        rows.append(dict(tag=r['tag'],score=score,upper_bound=o['upper_bound'],seconds=r['seconds']))
    dump('REPLAY1273',dict(utc=utc(),status='PASS',regenerated_inputs=inputs,rows=rows,
        no_retained_answers_read=True,all_seals_and_pins_verified=True,all_children_reaped=True))
    clock('replay_complete');print('REPLAY PASS',len(inputs),'regenerated inputs',flush=True)
if __name__=='__main__':main()
