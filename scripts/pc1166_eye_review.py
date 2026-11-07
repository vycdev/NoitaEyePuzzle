"""Prospective agent review of full legal outputs; same frozen search core.

No user input is requested. The root executor inspects a printed full witness;
only a coherent English/Finnish passage warrants the stop marker. A27v3 remains
reported independently. No new crib, scoring fit or source lookup is allowed.
"""
from pc1166_common import *
import pc1166_eye_chron as eye
STOP=G/'eye/TIER2_STOP1166.json'
class Tier2Stop(Exception):pass

def physical_completion(d,key,ct):
    from pc1166_solver import decode
    pt=decode(d,key,ct)
    if pt is None:return None
    assert eye.legal_key(d,'R2',key) and eye.literal(d,key,pt)==ct and eye.encode(d,key,pt)==ct
    return dict(status='SAT',key=copy.deepcopy(key),plaintext=pt,literal_reencrypts=True,legal_bank=True)

def review_call(d,ct,tag,seconds,crib=None,dials=None,support=False):
    if STOP.exists():raise Tier2Stop
    match=re.search(r'_(Eye|parent_null|iid|conditioned)([0-9]+)$',tag);assert match
    kind,case=match.group(1),int(match.group(2));entry=next(e for e in read(R/'EYE_INPUT_SEAL1166.json')['entries'] if e['kind']==kind and e['case']==case)
    fullct=read(ROOT/entry['input']['path'])['ciphertext'];cache=G/f'eye/key_witness_{d["id"]}_{kind}{case}.json'
    ip=G/f'inputs/{tag}_call.json';op=G/f'outputs/{tag}.json';log=G/f'outputs/{tag}_controller.log';write(ip,dict(design=d,ciphertext=ct,tag=tag,seconds=seconds,crib=crib,dials=dials,support=support));tick=time.monotonic()
    if cache.exists():
        source_pin=read(cache)['witness'];full=read(ROOT/source_pin['path']);assert full['full_input']==entry['input']
        o=dict(status='SAT',key=full['key'],plaintext=[row[:len(cy)] for row,cy in zip(full['plaintext'],ct)],literal_reencrypts=True,legal_bank=True,verified_full_key_source=source_pin)
        eye.verify(d,'R2',ct,o);write(op,o);write(log,dict(rule='Exact prefix of an independently re-encrypted full legal key; no new fitted search',source=source_pin))
        c=dict(returncode=0,outer_capped=False,reason=None,seconds=time.monotonic()-tick,command=[],log=pin(log),peak_rss_bytes=0,reaped=True,owned_child_started=False)
    else:
        c=child([sys.executable,'-B','scripts/pc1166_review_worker.py',str(ip),str(op)],seconds,log)
        if c['returncode']==0 and op.exists():o=read(op)
        else:o=dict(status='CAPPED' if c['outer_capped'] or c['returncode']==71 else 'ERROR',call=c);write(op,o)
    result=dict(status=o['status'],seconds=c['seconds'],input=pin(ip),output=pin(op),call=c)
    if o['status']=='SAT':
        begin=time.monotonic();full=physical_completion(d,o['key'],fullct)
        if full is not None:
            fp=G/f'outputs/{tag}_complete.json'
            full.update(full_input=entry['input'],source_horizon={441:49,882:98,1027:1027}[sum(map(len,ct))],source_prefix_output=result['output']);
            write(fp,full)
            if not cache.exists():write(cache,dict(witness=pin(fp)))
            if kind=='Eye':
                text='\n'.join(''.join(ABC[a] for a in row) for row in full['plaintext']);p=R/'FULL_WITNESS_REVIEW1166.json';q=read(p) if p.exists() else dict(candidates=[])
                digest=hashlib.sha256(text.encode()).hexdigest()
                if not any(v.get('text_sha256')==digest for v in q['candidates']):
                    q['candidates'].append(dict(host=d['id'],tag=tag,text_sha256=digest,output=pin(fp),call=result,source_horizon=full['source_horizon'],completion_seconds=time.monotonic()-begin,criterion='Coherent connected English/Finnish passage, not isolated words or score alone. Root agent only; no user input.'));write(p,q)
                    print('FULL_LEGAL_WITNESS_FOR_AGENT_REVIEW',tag,'\n'+text+'\nEND_FULL_LEGAL_WITNESS',flush=True)
    return result

def finalize_stop():
    request=read(STOP);candidate=next(q for q in read(R/'FULL_WITNESS_REVIEW1166.json')['candidates'] if q['tag']==request['tag']);o=read(ROOT/candidate['output']['path']);text='\n'.join(''.join(ABC[a] for a in row) for row in o['plaintext']);rows=read(R/'EYE_PROGRESS1166.json')['rows'];commit=read(R/'EYE_IMPORT1166.json')['freeze_commit'];found=False
    for r in rows:
        if r['host']==candidate['host'] and r['kind']=='Eye' and r['horizon']==1027:
            r.update(exact_text=text,key=o['key'],freeze_commit=commit,readable_manual=True,manual_review_reason=request['reason']);found=True
    if not found:
        from pc1166_readability import features,independent_features
        f=features(o['plaintext']);ind=independent_features(o['plaintext']);assert all(abs(f[k]-ind[k])<1e-7 for k in f)
        rows.append(dict(host=candidate['host'],horizon=1027,characters=1027,kind='Eye',case=0,status='SAT',seconds=candidate['completion_seconds'],declared_cap_seconds=0,proof_source='Deterministic full-key completion from horizon'+str(candidate['source_horizon']),call=dict(status='SAT',seconds=candidate['completion_seconds'],output=candidate['output'],call=dict(peak_rss_bytes=0,reaped=True,owned_child_started=False),source_prefix_call=candidate['call']),A27v3=f,accepted_v3=f['accepted_v3'],exact_text=text,key=o['key'],freeze_commit=commit,readable_manual=True,manual_review_reason=request['reason']))
    summary=[]
    for d in eye.DESIGNS:
        for H in [49,98,1027]:
            s=dict(host=d['id'],horizon=H)
            for kind,count in [('Eye',1),('parent_null',4),('iid',8),('conditioned',8)]:
                rr=[r for r in rows if r['host']==d['id'] and r['horizon']==H and r['kind']==kind];counts=dict(collections.Counter(r['status'] for r in rr))
                if count>len(rr):counts['UNRUN_TIER2_STOP']=count-len(rr)
                s[kind]=dict(counts=counts,seconds=sum(r['seconds'] for r in rr),expected=count,recorded=len(rr))
            summary.append(s)
    write(R/'EYE_VERDICTS1166.json',dict(rows=rows,summary=summary,readable_Eye=True,manual_review=True,one_original_import=True,freeze_commit=commit,stopped_for_Tier2=True))
    witnesses=[dict(host=r['host'],kind=r['kind'],horizon=r['horizon'],case=r['case'],characters=r.get('characters',{49:441,98:882,1027:1027}[r['horizon']]),output=r['call']['output'],both_encoders=True) for r in rows if r['status']=='SAT'];write(R/'EYE_REENCRYPTION1166.json',dict(status='PASS',witnesses=witnesses,Eye_seed_replays=20,verified_inline_before_review=True))
    files=[p for p in G.rglob('*') if p.is_file() and (p.is_relative_to(G/'eye') or p.name.startswith('eye_'))];write(R/'EYE_GENERATED_PINS1166.json',dict(files=[pin(p) for p in sorted(files)],all_hashes_within_frozen_Eye_stage=True))
    with (ROOT/'notes/PCHRON_20261107.md').open('a') as f:f.write('\nReadable Eye witness; stopping for Tier2. '+candidate['host']+'; freeze commit '+commit+'; R2 bank/dials; literal named-rank clock rule and both exact encoders verified. Key '+json.dumps(o['key'])+'\n\n'+text+'\n')
    clock('stage4_stopped_for_Tier2');checkpoint('stage4 readable full witness; stopped for Tier2')

def freeze():
    assert read(R/'REVIEW_PREFLIGHT1166.json')['status']=='PASS'
    assert read(R/'HALL_KERNEL1166.json')['status']=='PASS'
    assert read(R/'KEY_BINDING_CONTROL1166.json')['status']=='PASS'
    assert not STOP.exists()
    eye.freeze();x=read(R/'FREEZE1166.json');x.update(entrypoint='python -B scripts/pc1166_eye_review.py run',review_rule='Root agent inspects any full SAT output for coherent connected English/Finnish, regardless of English-trained A27v3. No user question, new source lookup, changed crib or new fit. A confirmed passage writes its tag/reason to generated/pc1166/eye/TIER2_STOP1166.json; the currently owned numerical leaf is killed/reaped by its parent within1second and no further call starts. Exact text/key/rule/freezecommit are retained for Tier2.',search_core_unchanged=True,complete_key_rule='Every SAT key at every horizon is deterministically decoded and checked on its full9message input, identically forEye,nulls,andrandoms. A full legal witness may supply later horizon SAT verdicts for the same host/input without another fitted search. Root reviews fullEyeplaintext regardless of A27v3.',review_worker=pin(ROOT/'scripts/pc1166_review_worker.py'));write(R/'FREEZE1166.json',x);checkpoint('stage4 prospective full-witness English/Finnish review rule before import')
if __name__=='__main__':
    if sys.argv[1]=='freeze':freeze()
    else:
        eye.call=review_call
        try:eye.run()
        except Tier2Stop:finalize_stop()
