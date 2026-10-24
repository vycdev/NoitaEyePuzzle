"""Postprocess frozen magician-procedure trials and verify displays with physical decks."""
import collections,csv,gzip,hashlib,itertools,json,sys,time
from pathlib import Path
from datetime import datetime,timezone
import magician_procedures_20261024 as primary
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/magician_procedures_20261024';GEN=OUT/'generated'
END=time.perf_counter()+600

def guard():
    primary.guard()
    if time.perf_counter()>END:raise TimeoutError('600 second postprocessing cap')
def load(p):return json.loads((OUT/p).read_bytes())
def save(p,obj):
    with (OUT/p).open('x',encoding='utf8') as f:json.dump(obj,f,ensure_ascii=True,indent=2);f.write('\n')
def cut(d,k):k%=len(d);return d[k:]+d[:k]
def shuf(d,name):
    d=list(d);n=len(d)
    if name.startswith(('in','out')):
        m=(n+1)//2 if name.endswith('42') else n//2
        a=d[:m];b=d[m:];ans=[]
        if name.startswith('in'):a,b=b,a
        while a or b:
            if a:ans.append(a.pop(0))
            if b:ans.append(b.pop(0))
        return ans
    if name.startswith('monge'):
        ans=[];above=name=='monge_under'
        while d:
            x=d.pop(0)
            if above:ans.insert(0,x)
            else:ans.append(x)
            above=not above
        return ans
    if name=='milk':
        ans=[]
        while d:
            a=d.pop(0);pair=[a]
            if d:pair.append(d.pop())
            ans[:0]=pair
        return ans
    ans=[]
    while d:
        if name.startswith('under_down'):d.append(d.pop(0))
        ans.append(d.pop(0))
        if name.startswith('down_under') and d:d.append(d.pop(0))
    if name.endswith('stack'):ans.reverse()
    return ans

def move(d,recipe,k):
    d=list(d);k%=len(d)
    if recipe=='cut_left':return cut(d,k)
    if recipe=='cut_right':return cut(d,-k)
    if recipe=='reverse_top':return list(reversed(d[:k]))+d[k:]
    if recipe=='deal_bottom':
        pile=[]
        for _ in range(k):pile.insert(0,d.pop(0))
        return d+pile
    prefix,s=recipe.split(':')
    if prefix=='fixed':return shuf(d,s)
    if prefix=='power':
        for _ in range(k):d=shuf(d,s)
        return d
    if prefix=='cut_then':return shuf(cut(d,k),s)
    if prefix=='then_cut':return cut(shuf(d,s),k)
    if prefix=='conjugate':return cut(shuf(cut(d,-k),s),k)
    if prefix=='opposite_conjugate':return cut(shuf(cut(d,k),s),-k)
    raise ValueError(recipe)

def own_decode(bank,deck,wire,r,timing):
    chars=bank['chars'];qs=[tuple(move(range(83),bank['recipe'],k)) for k in bank['k']]
    qs_groups={}
    for ch,q in zip(chars,qs):qs_groups.setdefault(q,[]).append(ch)
    states={tuple(deck):(1,'')};matched=0
    if timing=='before':
        if deck[r]!=wire[0]:return 0,0,1,''
        matched=1;wire=wire[1:]
    for value in wire:
        nxt={}
        for d,(count,text) in states.items():
            for q,letters in qs_groups.items():
                nd=tuple(d[j] for j in q)
                if nd[r]!=value:continue
                nt=text+min(letters);nc=count*len(letters)
                if nd in nxt:
                    c,t=nxt[nd];nxt[nd]=(c+nc,min(t,nt))
                else:nxt[nd]=(nc,nt)
        if not nxt:break
        states=nxt;matched+=1
        assert len(states)<=10000,'independent verification frontier cap'
    text=min(t for _,t in states.values());count=sum(c for c,_ in states.values())
    decoded=matched-(timing=='before')
    if timing=='before' and matched==len(wire)+1:count*=len(chars);text+=min(chars)
    return matched,decoded,count,text

def replay(bank,deck,text,r,timing,next_read=False):
    ds=list(deck);out=[];ks=dict(zip(bank['chars'],bank['k']))
    for ch in text:
        if timing=='before':out.append(ds[r])
        ds=move(ds,bank['recipe'],ks[ch])
        if timing=='after':out.append(ds[r])
    if next_read:out.append(ds[r])
    return out

def main():
    guard();summary=load('SUMMARY.json');protocol=load('PROTOCOL.json');old=load('generated/TOP50_CONFIGS.json')
    assert hashlib.sha256((ROOT/'scripts/magician_procedures_20261024.py').read_bytes()).hexdigest()==protocol['source_sha256']
    threshold=min(r['decoded_sum'] for r in old);rows=[];counts=collections.Counter();total=0;predicates=0;decoded_sum=0;maximum=0;capped=0;complete=0
    with gzip.open(GEN/'TRIALS.csv.gz','rt',encoding='utf8',newline='') as f:
        reader=csv.reader(f);header=next(reader)
        for row in reader:
            total+=1;assert int(row[0])==total;counts[row[1]]+=1;predicates+=int(row[6]);decoded_sum+=int(row[7]);maximum=max(maximum,int(row[8]));complete+=int(row[9]);capped+=int(row[11])
            if int(row[7])>=threshold:rows.append(row)
            if total%1000000==0:guard();print(json.dumps(dict(stage='scalar_verification',rows=total)),flush=True)
    assert total==summary['totals']['configurations']
    assert predicates==summary['totals']['predicate_passing_configurations']
    assert decoded_sum==summary['totals']['decoded_letters']
    assert complete==summary['totals']['complete_messages'] and capped==summary['totals']['capped_messages']
    assert maximum==summary['totals']['max_decoded']
    expected=protocol['effective_configurations']-summary['historical_exact_repeats_skipped'];assert total==expected
    with (OUT/'BANK_RESULTS.csv').open(encoding='utf8',newline='') as f:
        bankstats=list(csv.DictReader(f))
    assert len(bankstats)==protocol['effective_banks']
    for b in bankstats:assert counts[b['bank']]==int(b['configurations'])
    banks={b['id']:b for b in load('generated/BANKS.json')['banks']};decks={d['name']:bytes(d['values']) for d in protocol['decks']}
    raw=(ROOT/protocol['input']['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==protocol['input']['sha256']
    messages={n:v['values'] for n,v in json.loads(raw)['messages'].items()};candidates=[];phys=0
    for row in rows:
        guard();bid=row[1];bank=banks[bid].copy();bank['qs']=tuple(bytes(primary.operation(range(83),bank['recipe'],k)) for k in bank['k']);r=int(row[3]);timing=row[4];frame=row[5];d=decks[row[2]];out=[]
        for name in primary.NAMES:
            w=messages[name];deck=d if frame=='c0_metadata' else d[w[0]:]+d[:w[0]]
            v=primary.decode_core(primary.inverse(deck)[:83],w[1:],primary.bank_groups(bank,r),bank['chars'],r,timing)
            v.update(message=name,language_score=primary.score(v['text']),replay=True);out.append(v)
        c=dict(id=int(row[0]),bank=bid,deck=row[2],slot=r,timing=timing,frame=frame,predicate_pass=bool(int(row[6])),decoded_sum=sum(v['decoded'] for v in out),longest=max(v['decoded'] for v in out),language_score=round(sum(v['language_score'] for v in out)/9,8),messages=out)
        assert c['decoded_sum']==int(row[7]) and c['longest']==int(row[8])
        candidates.append(c)
    candidates.sort(key=lambda c:(-c['decoded_sum'],-c['language_score'],c['id']));chosen=candidates[:50];assert len(chosen)==50
    save('generated/FINAL_TOP50_CONFIGS.json',chosen)
    individual=load('generated/TOP50_OUTPUTS.json')
    for c in chosen:
        for v in c['messages']:
            guard();bank=banks[c['bank']];d=decks[c['deck']];whole=messages[v['message']];deck=d if c['frame']=='c0_metadata' else d[whole[0]:]+d[:whole[0]]
            got=own_decode(bank,deck,whole[1:],c['slot'],c['timing'])
            assert got==(v['matched'],v['decoded'],v['count'],v['text']),(c['id'],v['message'],got,v)
            if v['matched']:assert replay(bank,deck,v['text'],c['slot'],c['timing'],c['timing']=='before' and v['status']!='COMPLETE')==whole[1:1+v['matched']]
            phys+=1
    for v in individual:
        guard();bank=banks[v['bank']];d=decks[v['deck']];whole=messages[v['message']];deck=d if v['frame']=='c0_metadata' else d[whole[0]:]+d[:whole[0]]
        got=own_decode(bank,deck,whole[1:],v['slot'],v['timing']);assert got==(v['matched'],v['decoded'],v['count'],v['text'])
        if v['matched']:assert replay(bank,deck,v['text'],v['slot'],v['timing'],v['timing']=='before' and v['status']!='COMPLETE')==whole[1:1+v['matched']]
        phys+=1
    baselines=load('BASELINE.json')['files'];unchanged=[]
    for b in baselines:
        if b['path'] in ['AGENTS.md','notes/IDEAS.md','README.md','data/research-map.json']:continue
        assert hashlib.sha256((ROOT/b['path']).read_bytes()).hexdigest()==b['sha256'];unchanged.append(b['path'])
    report=dict(completed_utc=datetime.now(timezone.utc).isoformat(),status='PASS',scalar_rows=total,exact_nominal_configurations=protocol['nominal_configurations'],effective_before_historical_skips=protocol['effective_configurations'],within_menu_aliases=protocol['nominal_configurations']-protocol['effective_configurations'],historical_exact_skips=summary['historical_exact_repeats_skipped'],predicate_passing_configurations=predicates,decoded_letters=decoded_sum,longest_decode=maximum,complete_messages=complete,capped_messages=capped,ranking_boundary=threshold,candidates_recomputed=len(candidates),final_top_configurations=50,independent_physical_checks=phys,unchanged_historical_files=unchanged,clarification='SUMMARY.exact_alias_configurations includes the two historical skips; within_menu_aliases here separates them correctly. Final reading follows owner priority length, then language; the original diagnostic tie-break selection remains preserved.')
    save('VERIFICATION.json',report)
    lines=[]
    for i,c in enumerate(chosen,1):
        b=banks[c['bank']];lines.append(f"CONFIG {i}: id={c['id']} {b['recipe']} {b['map']} {b['alphabet']} {c['deck']} slot{c['slot']} {c['timing']} {c['frame']} predicates={c['predicate_pass']} sum={c['decoded_sum']} score={c['language_score']}")
        for v in c['messages']:lines.append(f"  {v['message']} decoded={v['decoded']} matched={v['matched']} paths={v['count']} forced={v['forced']!r} witness={v['text']!r}")
    lines.append('TOP 50 INDIVIDUAL OUTPUTS')
    for i,v in enumerate(individual,1):lines.append(f"OUTPUT {i}: id={v['config']} {v['message']} decoded={v['decoded']} paths={v['count']} witness={v['text']!r}")
    with (GEN/'FINAL_READING.txt').open('x',encoding='utf8') as f:f.write('\n'.join(lines)+'\n')
    print(json.dumps(report),flush=True)
if __name__=='__main__':main()
