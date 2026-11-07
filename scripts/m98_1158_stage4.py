"""One frozen Eye import and complete exact legality/first-death comparisons."""
from m98_1158_stage3 import run_decode,make_null
from m98_1158_models import *
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
def compact(o):return {k:v for k,v in o.items() if k not in ('key','plaintext','selection','child')}
def summary(rows):
    deaths=sorted(r['first_death'] for r in rows if r.get('status')=='UNSAT' and isinstance(r.get('first_death'),int))
    counts={s:sum(r.get('status')==s for r in rows) for s in ['SAT','UNSAT','CAPPED']}
    return dict(counts=counts,total=len(rows),settled_deaths=len(deaths),band95=[deaths[round((len(deaths)-1)*p)] for p in [.025,.975]] if deaths else None,minimum=min(deaths) if deaths else None,maximum=max(deaths) if deaths else None,SAT_truth_bounds=[counts['SAT']/len(rows),(counts['SAT']+counts['CAPPED'])/len(rows)] if rows else None)
def main():
    clock('stage4_start');started=time.monotonic();selected=read(R/'SELECTION1158.json')['selected'];gated=read(R/'OWNER_GATE1158.json')['passed']
    # Runtime adapter affects synthetic calibration only. The owner-gated
    # consumer/source/null code and actual Eye process/budget stay identical.
    decoder=read(R/'DECODER_FREEZE1158.json')
    for name in ['m98_1158_models.py','m98_1158_sourcesat.py','m98_1158_nat.py','m98_1158_nulls.py','m98_1158_stage3.py']:
        old=next(p for p in decoder['code'] if p['path']=='scripts/'+name);assert pin(ROOT/'scripts'/name)==old
    write(R/'CALIBRATION_BATCH1158.json',dict(scope='Synthetic random controls only',reason='Cold decimal catalog deserialization dominates projective call time. Existing frozenconsume()hasanimmutable@lru_cacheandnoinput-dependentpersistentstate.',unchanged_consumer=pin(ROOT/'scripts/m98_1158_models.py'),per_call_seconds=300,batch_seconds=900,memory_cap_bytes=6*1024**3,actual_Eye='Identical isolated300second child as in owner gate; no batching or cache policy change.',adapter=pin(ROOT/'scripts/m98_1158_batch.py'),before_single_Eye_import=True))
    import m98_1158_readability as lm
    lm.prepare()
    frozen=dict(status='FROZEN_BEFORE_SINGLE_EYE_IMPORT',models=selected,gated=gated,ungated=[n for n in selected if n not in gated],input='data/derived/messages.json',raw_sha256=RAW_SHA,framed_packet_sha256=PACKET_SHA,body_order=['east1','west1','east2','west2','east3','west3','east4','west4','east5'],drop_c0=True,lengths=L,horizon=1027,source='Physical legal A27text only; source-copy union, book grammar and language score are not imposed on Eye/random/nulldecoders.',crib_letters={n:0 for n in selected},crib_menus='Not applicable: both conditional bounds clear ciphertext-only. No944/980/1001template or decoy access.',per_call_seconds=300,stage4_seconds=1800,memory_cap_bytes=6*1024**3,memory_method='Own-child RSSsupervisor0.25s; no virtual-address rlimit available in this Darwin sandbox.',numerical_workers_max=2,threads=1,random=dict(iid=64,opening_conditioned=64,seeds=list(range(1158250000,1158250064)),paired_across_models=True,law='Exact1151sequential uniform allowed-label colouring of opening/mask union and adjacency/fork inequalities. No copied-span or histogram conditioning; not uniform over conditional packets.'),Eye_parent_nulls=dict(seeds=list(range(1158300000,1158300004)),law='Unchanged1084strict4cell block shuffle: all original isomorph spans and borders locked, all body histograms, exact tree/mask and no doubles preserved;10000attempt constructor cap is UNKNOWN, not a replacement null.'),first_death='Prefix-order independent phase intersections. Before first empty phase every phase has a legal complete function, furnishing a prefix witness; the first empty intersection certifies exact earliest death. Full1027UNSATis therefore exact, even if the loop stops at that certificate.',success='Only gated route may claim recovery. Every complete SATkey physically reencrypts every message and A27v3scores it report-only; ungatedSATis legality only. Readable text must be written exactly with rule and commit.',prior_knowledge='All-nine public framing,83labels,no doubles,openingtree,E1/W1mask and copied-span geometry were used in synthetic design. No held-out message9claim. Unexamined prediction is exact full physical legality and readability of these frozen alphabets.',decoder_freeze=pin(R/'DECODER_FREEZE1158.json'),code=[pin(p) for p in (ROOT/'scripts').glob('m98_1158_*') if p.suffix in ('.py','.cpp')],Eye_imports=0)
    write(R/'FREEZE1158.json',frozen);checkpoint('stage4 FREEZE1158 before sole Eye import')
    assert subprocess.check_output(['git','show','origin/main:results/marathon98_1158_20261107/FREEZE1158.json'])==(R/'FREEZE1158.json').read_bytes()
    def call(name,ct,tag):
        assert time.monotonic()-started<1500,'STAGE4time reserved for closeout'
        ip=G/f'inputs/eye_{tag}_{name}.json';write(ip,dict(mode='decode',name=name,ciphertext=ct));op,o=run_decode(ip,'eye_'+tag+'_'+name)
        if o.get('status')=='SAT':
            assert encode(name,o['key'],o['plaintext'])==ct==independent_encode(name,o['key'],o['plaintext'])
            o['A27_v3']=lm.score(o['plaintext']);write(op,o)
        return op,o
    calibration=[];allpins=[]
    for name in selected:
        rr=[];records=[];meta=[]
        for kind in ('iid','opening_conditioned'):
            for case in range(64):
                seed=1158250000+case;ct=random_packet(seed,kind!='iid');tag=f'{kind}{case}'
                ip=G/f'inputs/eye_{tag}_{name}.json';op=G/f'outputs/eye_{tag}_{name}_decode.json';write(ip,dict(mode='decode',name=name,ciphertext=ct))
                records.append(dict(input=str(ip),output=str(op)));meta.append((kind,case,seed,ct,op))
        bip=G/f'inputs/eye_calibration_batch_{name}.json';bop=G/f'outputs/eye_calibration_batch_{name}.json';write(bip,dict(records=records,cap=300))
        run=child('scripts/m98_1158_batch.py',[bip,bop],900,'eye_calibration_batch_'+name)
        for kind,case,seed,ct,op in meta:
            o=read(op) if op.exists() else dict(status='CAPPED',complete=False,where='Calibration batch watchdog')
            if o.get('status')=='SAT':
                assert encode(name,o['key'],o['plaintext'])==ct==independent_encode(name,o['key'],o['plaintext']);o['A27_v3']=lm.score(o['plaintext']);write(op,o)
            allpins.append(pin(op) if op.exists() else dict(status='CAPPED'));rr.append(dict(case=case,seed=seed,kind=kind,**compact(o)))
        calibration.append(dict(id=name,summaries={k:summary([r for r in rr if r['kind']==k]) for k in ('iid','opening_conditioned')},rows=rr));write(R/'RANDOM_BANDS1158.json',dict(rows=calibration,Eye_imports=0))
        clock('stage4_random_complete',id=name)
    latch=R/'EYE_IMPORT_STARTED1158.json';assert not latch.exists(),'NO_SECOND_EYE_IMPORT'
    write(latch,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),Eye_imports=1,freeze_pushed=True))
    rawpath=ROOT/'data/derived/messages.json'
    raw=rawpath.read_bytes() if rawpath.exists() else subprocess.check_output(['git','show',read(R/'PINS1158.json')['commit']+':data/derived/messages.json'])
    assert hashlib.sha256(raw).hexdigest()==RAW_SHA
    src=json.loads(raw)['messages'];ct=[src[n]['values'][1:] for n in frozen['body_order']]
    packet=(json.dumps(dict(ciphertext=ct),indent=2,sort_keys=True)+'\n').encode();assert hashlib.sha256(packet).hexdigest()==PACKET_SHA
    assert list(map(len,ct))==L and len(set(sum(ct,[])))==83
    ep=G/'inputs/EYE_INPUT1158.json';ep.write_bytes(packet);allpins.append(pin(ep));write(R/'EYE_INPUT_SEAL1158.json',dict(packet=pin(ep),raw_sha256=RAW_SHA,Eye_imports=1))
    nulls=[];nullcerts=[]
    for case in range(4):
        n=make_null(ct,1158300000+case,f'eye_parent{case}');nulls.append(n)
        if n['status']=='PASS':
            replay=make_null(ct,1158300000+case,f'eye_parent{case}_replay');assert replay==n
            nullcerts.append(dict(case=case,seed=1158300000+case,status='PASS',certificate=n['certificate']))
        else:nullcerts.append(dict(case=case,status=n['status'],reason=n.get('reason')))
    write(R/'EYE_NULL_REPLAY1158.json',dict(rows=nullcerts,inside_single_Eye_stage=True))
    rows=[]
    for name in selected:
        op,o=call(name,ct,'parent');allpins.append(pin(op) if op.exists() else dict(status='CAPPED'))
        nr=[]
        for case,n in enumerate(nulls):
            if n['status']=='PASS':
                np,no=call(name,n['ciphertext'],f'parentnull{case}');allpins.append(pin(np) if np.exists() else dict(status='CAPPED'));nr.append(compact(no))
            else:nr.append(dict(status='CAPPED',where='NULL_CONSTRUCTION'))
        bands=next(r['summaries'] for r in calibration if r['id']==name);death=o.get('first_death');band=bands['opening_conditioned']['band95']
        row=dict(id=name,route='GATED_FULL_DECODE' if name in gated else 'UNGATED_EXACT_LEGALITY',horizon=1027,parent=compact(o),nulls=nr,random=bands,Eye_death_inside_conditioned_empirical_band=band[0]<=death<=band[1] if band and isinstance(death,int) else None);rows.append(row)
        if o['status']=='SAT' and o.get('A27_v3',{}).get('accepted_v3'):
            text=[''.join(ABC[a] for a in row) for row in o['plaintext']]
            alert=dict(id=name,plaintext=text,key=o['key'],rule=frozen,commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),output=pin(op));write(R/'READABLE_ALERT1158.json',alert)
            with (ROOT/'notes/MARATHON98_20261107.md').open('a') as f:f.write('\nREADABLEA27v3LEAD:'+json.dumps(alert)+'\n')
            print('READABLE_EYE_TEXT',json.dumps(text),flush=True)
        write(R/'EYE_VERDICTS1158.json',dict(rows=rows,Eye_imports=1,readable_outputs=sum(r['parent'].get('A27_v3',{}).get('accepted_v3',False) for r in rows)))
    # Pin every Eye-stage cache/log here. Closeout reuses these pins instead of
    # opening or hashing any Eye-derived file a second time.
    recorded={p['path'] for p in allpins if 'path' in p}
    for p in G.rglob('*'):
        if p.is_file() and 'eye' in p.name.lower() and str(p.relative_to(ROOT)) not in recorded:allpins.append(pin(p))
    write(R/'EYE_STAGE_ARTIFACTS1158.json',dict(files=allpins,hashes_taken_inside_stage4=True,replay_does_not_reopen_original_Eye=True))
    write(R/'STAGE4_TIMING1158.json',dict(seconds=time.monotonic()-started,cap_seconds=1800));assert time.monotonic()-started<1800
    clock('stage4_complete',Eye_imports=1,parents=[(r['id'],r['parent']['status'],r['parent'].get('first_death')) for r in rows]);checkpoint('stage4 single Eye import exact first deaths and random null bands')
if __name__=='__main__':main()
