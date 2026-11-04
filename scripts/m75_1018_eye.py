"""Only a newly gated alphabet may open and consume the framed Eye packet."""
from m75_1018_common import *
from m75_1018_search import run,prior
from m75_1018_pilot import ties_for
from m75_1018_physical import encrypt,decode
from m75_1018_nulls import null904
import urllib.request
def scorer():
    from m75_1018_v3 import features,independent_features
    pins=read(ROOT/'results/small_key_gate_20261102/BOOKS.json')
    for bid in [11,84]:
        b=next(x for x in pins['rows']if x['book']==bid);dest=G/'books'/f'text{bid}.txt';src=ROOT/'results/small_key_gate_20261102/generated'/f'text{bid}.txt'
        if not dest.exists():
            if src.exists():shutil.copyfile(src,dest)
            else:
                raw=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=30).read().decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);dest.write_text(' '.join(re.sub('[^a-z]+',' ',raw[a.end():z.start()].lower()).split()))
        assert sha(dest)==b['normalized_sha256']
    text=(G/'books/text11.txt').read_text();pt=[[ABC[27].index(c)for c in text[1000+o:1000+o+n]]for o,n in zip(OFF,L)];a=features(pt);b=independent_features(pt)
    for k in a:assert(a[k]==b[k]if type(a[k])not in [int,float]else abs(a[k]-b[k])<1e-7)
    write(R/'SCORER1018.json',dict(owned_sha256=sha(ROOT/'scripts/m75_1018_v3.py'),primary_sha256=sha(ROOT/'scripts/rf1017_v3.py'),passed=True,control=a,independent=b,Finnish='Pinned1017/1014 transliterated counterpart; report-only plus literal text review'))
    return features
def inspect(h,ct,A,proposal,features):
    assert prior(h['q'],proposal)and encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct and decode('M61_A4',h['w'],h['q'],ct,A)==h['text']
    texts=[''.join(ABC[A][v]for v in b)for b in h['text']];pt=h['text']if A==27 else[[ABC[27].index(c)for c in b.translate(str.maketrans({'ä':'a','å':'a','ö':'o'}))]for b in texts]
    return dict(w=h['w'],q=h['q'],text=texts,reencrypted=1027,rule=proposal,alphabet=A,v3=features(pt),gate_commit=read(R/'GATE_PUSHED1018.json')['commit'])
def main():
    clock('stage4_before');g=read(R/'GATE_RESULT1018.json');allowed=g['authorized']
    if not allowed:
        write(R/'EYE_RESULT1018.json',dict(status='NOT_RUN_NO_OWNER_GATE',packet_parsed=False,arms=[dict(A=A,eye_calls=0,null_calls=0,eye_keys=0,null_keys=0,eye_caps=0,null_caps=0)for A in [27,30]]));write(R/'REQUEST_DRAFT_1018.json',dict(unsubmitted=True,reason='NO_NEW_OWNER_GATE_PASSED',actual_calls=0));clock('stage4_not_admitted');return
    f=read(R/'GATE_FREEZE1018.json');features=scorer();assert not(R/'EYE_ACCESS1018.json').exists()
    write(R/'EYE_ACCESS1018.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),alphabets=allowed,gate_result_sha256=sha(R/'GATE_RESULT1018.json'),prediction='Does the fixed finite opening menu have a legal complete A4 key under the newly gated source/key predicate? Prior all-nine structure, no held-out prediction.'))
    path=ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json';assert sha(path)==f['packet_sha256'];ct=read(path)['ciphertext'];validate_framing(ct);write(G/'EYE_INPUT1018.json',dict(ciphertext=ct));arms=[];draft=[]
    for A in [27,30]:
        if A not in allowed:continue
        arm=next(a for a in f['arms']if a['A']==A);proposal=arm['proposal'];es=read(ROOT/arm['menu']['path']);assert sha(ROOT/arm['menu']['path'])==arm['menu']['sha256'];rows=[];certs=[];candidates=[];start=time.monotonic();halt=None;nulls=[]
        for i in range(4):
            nul,cert=null904(ct,1018900000+4*([27,30].index(A))+i);assert nul is not None,cert;certs.append(cert);nulls.append(nul)
        write(R/f'EYE_NULL_CERTIFICATES_A{A}_1018.json',certs)
        def fits():return time.monotonic()-start+300<2400 and elapsed()+300+120<12600 and machine()+300<12000
        for i,nul in enumerate(nulls):
            ties=ties_for(nul)[0]if proposal in ['COPY','SCATTER']else[]
            for e in es:
                if not fits():halt='EYE40_MINUTE_OR_GLOBAL_BUDGET_DURING_NULLS';break
                s,hs=run(f'EYE_A{A}_n{i}_m{e["rank"]:05}',nul,e['known'],A,proposal,cap=300,ties=ties);rows.append(dict(kind='null',null=i,index=e['rank'],**s))
                if hs:candidates +=[dict(kind='null',call=s['name'],**inspect(h,nul,A,proposal,features))for h in hs];halt='NULL_KEY';break
                if not s['exhaustive']:halt='NULL_CAP';break
            if halt:break
        write(R/f'EYE_NULL_OUTPUT_SEAL_A{A}_1018.json',dict(outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows],before_parent_calls=True))
        if not halt:
            assert len(rows)==4*len(es)and all(s['exhaustive']and not s['hits']for s in rows)
            ties=ties_for(ct)[0]if proposal in ['COPY','SCATTER']else[]
            for e in es:
                if not fits():halt='EYE40_MINUTE_OR_GLOBAL_BUDGET_DURING_MENU';break
                s,hs=run(f'EYE_A{A}_m{e["rank"]:05}',ct,e['known'],A,proposal,cap=300,ties=ties);rows.append(dict(kind='eye',index=e['rank'],**s))
                if hs:candidates +=[dict(kind='eye',call=s['name'],**inspect(h,ct,A,proposal,features))for h in hs]
        if candidates:write(R/f'CANDIDATES_A{A}_1018.json',candidates)
        write(G/f'EYE_A{A}_rows.json',rows);write(R/f'EYE_OUTPUT_SEAL_A{A}_1018.json',dict(outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows]))
        nr=[s for s in rows if s['kind']=='null'];er=[s for s in rows if s['kind']=='eye'];complete=len(er)==len(es)and all(s['exhaustive']for s in er)
        arms.append(dict(A=A,status=halt or('EYE_KEYS'if any(s['hits']for s in er)else'EYE_EMPTY'if complete else'EYE_UNKNOWN'),null_calls=len(nr),null_keys=sum(s['hits']for s in nr),null_caps=sum(not s['exhaustive']for s in nr),eye_calls=len(er),eye_keys=sum(s['hits']for s in er),eye_caps=sum(not s['exhaustive']for s in er),complete=complete,readable=any(c['kind']=='eye'and c['v3']['accepted_v3']for c in candidates),wall_seconds=time.monotonic()-start))
        draft.append(dict(A=A,reason=halt,unsubmitted=True,remaining_null_ranks={str(i):[e['rank']for e in es if not any(s['null']==i and s['index']==e['rank']for s in nr)]for i in range(4)},remaining_eye_ranks=[e['rank']for e in es if not any(s['index']==e['rank']for s in er)],capped_calls=[s['name']for s in rows if not s['exhaustive']],measured_call_wall_seconds=[s['wall_seconds']for s in rows]))
        write(R/'EYE_RESULT1018.json',dict(arms=arms,packet_parsed=True));write(R/'REQUEST_DRAFT_1018.json',dict(unsubmitted=True,arms=draft));clock('stage4_arm_done',**arms[-1])
    clock('stage4_done')
if __name__=='__main__':main()
