"""Postprocess frozen magician-procedure trials and verify displays with physical decks."""
import collections,csv,gzip,hashlib,itertools,json,sys,time
from pathlib import Path
from datetime import datetime,timezone
import elmsley_and_classic_20261024 as primary
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/elmsley_and_classic_20261024';GEN=OUT/'generated'
END=time.perf_counter()+600

def guard():
    primary.guard()
    if time.perf_counter()>END:raise TimeoutError('600 second postprocessing cap')
def load(p):return json.loads((OUT/p).read_bytes())
def save(p,obj):
    with (OUT/p).open('x',encoding='utf8') as f:json.dump(obj,f,ensure_ascii=True,indent=2);f.write('\n')
def cut(d,k):k%=len(d);return d[k:]+d[:k]
def move(d,recipe,k):
    return [c for c,face in primary.physical([(c,0) for c in d],recipe,k)]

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
    guard();binary_checks=0
    for k,order,policy in itertools.product(range(83),['msb','lsb'],['minimal','zero_empty','seven']):
        n=k;digits=[]
        while n:digits.append(str(n%2));n//=2
        if not digits and policy!='zero_empty':digits=['0']
        if policy=='seven':digits+=['0']*(7-len(digits))
        expected=''.join(reversed(digits)) if order=='msb' else ''.join(digits)
        assert primary.bits(k,order,policy)==expected;binary_checks+=1
    summary=load('SUMMARY.json');protocol=load('PROTOCOL.json');old=load('generated/TOP50_CONFIGS.json')
    assert hashlib.sha256((ROOT/'scripts/elmsley_and_classic_20261024.py').read_bytes()).hexdigest()==protocol['source_sha256']
    expected_tuples=set(itertools.product([d['name'] for d in protocol['decks']],map(str,range(83)),['after','before'],['c0_metadata','c0_initial_left_cut']))
    prior_bank=None;seen_tuples=set()
    threshold=min(r['decoded_sum'] for r in old);rows=[];counts=collections.Counter();total=0;predicates=0;decoded_sum=0;maximum=0;capped=0;complete=0
    with gzip.open(GEN/'TRIALS.csv.gz','rt',encoding='utf8',newline='') as f:
        reader=csv.reader(f);header=next(reader)
        for row in reader:
            if row[1]!=prior_bank:
                if prior_bank is not None:assert seen_tuples==expected_tuples
                prior_bank=row[1];seen_tuples=set()
            config_tuple=tuple(row[2:6]);assert config_tuple in expected_tuples and config_tuple not in seen_tuples;seen_tuples.add(config_tuple)
            total+=1;assert int(row[0])==total;counts[row[1]]+=1;predicates+=int(row[6]);decoded_sum+=int(row[7]);maximum=max(maximum,int(row[8]));complete+=int(row[9]);capped+=int(row[11])
            if int(row[7])>=threshold:rows.append(row)
            if total%1000000==0:guard();print(json.dumps(dict(stage='scalar_verification',rows=total)),flush=True)
    assert seen_tuples==expected_tuples
    assert total==summary['totals']['configurations']
    assert predicates==summary['totals']['predicate_passing_configurations']
    exact_structural=sum(len(s['passing_slots']) for s in load('generated/STRUCTURAL.json')['rows'])*18*4
    assert predicates==exact_structural
    assert decoded_sum==summary['totals']['decoded_letters']
    assert complete==summary['totals']['complete_messages'] and capped==summary['totals']['capped_messages']
    assert maximum==summary['totals']['max_decoded']
    expected=protocol['effective_configurations']-summary['historical_exact_repeats_skipped'];assert total==expected
    with (OUT/'BANK_RESULTS.csv').open(encoding='utf8',newline='') as f:
        bankstats=list(csv.DictReader(f))
    assert len(bankstats)==protocol['effective_banks']
    for b in bankstats:assert counts[b['bank']]==int(b['configurations'])==18*83*4
    family_stats={};recipe_stats={}
    for b in bankstats:
        for table,key in [(family_stats,b['recipe'].split('/')[0]),(recipe_stats,b['recipe'])]:
            s=table.setdefault(key,collections.Counter());s['banks']+=1
            for field in ['configurations','message_trials','predicate_passing_configurations','complete_messages','capped_messages']:s[field]+=int(b[field])
            s['longest']=max(s['longest'],int(b['max_decoded']))
    for filename,table in [('FAMILY_RESULTS.csv',family_stats),('RECIPE_RESULTS.csv',recipe_stats)]:
        with (OUT/filename).open('x',encoding='utf8',newline='') as f:
            w=csv.writer(f);w.writerow(['recipe','banks','configurations','message_trials','predicate_passing_configurations','complete_messages','capped_messages','longest'])
            for key,s in table.items():w.writerow([key]+[s[x] for x in ['banks','configurations','message_trials','predicate_passing_configurations','complete_messages','capped_messages','longest']])
    overlap=load('OVERLAP.json');factor=18*83*4
    coverage=dict(raw_recipe_map_declarations=overlap['raw_declarations'],unsupported_declarations=len(overlap['unsupported']),historical_exact_bank_declarations=len(overlap['historical_exact_bank_skips']),internal_alias_declarations=overlap['within_menu_aliases'],new_banks=protocol['effective_banks'],configurations_per_bank=factor,tested_configurations=total,structural_passes=predicates,unsupported_nominal_configurations=len(overlap['unsupported'])*factor,historical_bank_nominal_configurations=len(overlap['historical_exact_bank_skips'])*factor,internal_alias_configurations=overlap['within_menu_aliases']*factor,held_read='Analytic rejection for every slot; not added to tested settings.',legacy_summary_fields='SUMMARY.exact_alias_configurations combines unsupported, prior-bank and internal-alias declarations; SUMMARY.historical_exact_repeats_skipped counts only per-config skips remaining inside the new banks, and is zero. This receipt separates the before-input bank skips accurately.')
    assert total+coverage['unsupported_nominal_configurations']+coverage['historical_bank_nominal_configurations']+coverage['internal_alias_configurations']==protocol['nominal_configurations']
    save('COVERAGE.json',coverage)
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
    report=dict(completed_utc=datetime.now(timezone.utc).isoformat(),status='PASS',independent_binary_representation_checks=binary_checks,scalar_rows=total,exact_nominal_configurations=protocol['nominal_configurations'],effective_before_historical_skips=protocol['effective_configurations'],within_menu_aliases=load('OVERLAP.json')['within_menu_aliases']*18*83*4,prior_bank_declaration_skips=len(load('OVERLAP.json')['historical_exact_bank_skips']),unsupported_declarations=len(load('OVERLAP.json')['unsupported']),historical_exact_skips=summary['historical_exact_repeats_skipped'],predicate_passing_configurations=predicates,decoded_letters=decoded_sum,longest_decode=maximum,complete_messages=complete,capped_messages=capped,ranking_boundary=threshold,candidates_recomputed=len(candidates),final_top_configurations=50,independent_physical_checks=phys,unchanged_historical_files=unchanged,clarification='Canonical banks exclude exact prior magician banks and internal aliases before input. Unsupported forward-only return maps are separately reported. Final ranking is total inferred length, then language, then ID.')
    save('VERIFICATION.json',report)
    lines=[]
    for i,c in enumerate(chosen,1):
        b=banks[c['bank']];lines.append(f"CONFIG {i}: id={c['id']} {b['recipe']} {b['map']} {b['alphabet']} {c['deck']} slot{c['slot']} {c['timing']} {c['frame']} predicates={c['predicate_pass']} sum={c['decoded_sum']} score={c['language_score']}")
        for v in c['messages']:lines.append(f"  {v['message']} decoded={v['decoded']} matched={v['matched']} paths={v['count']} forced={v['forced']!r} witness={v['text']!r}")
    lines.append('TOP 50 INDIVIDUAL OUTPUTS')
    for i,v in enumerate(individual,1):lines.append(f"OUTPUT {i}: id={v['config']} {v['message']} decoded={v['decoded']} paths={v['count']} witness={v['text']!r}")
    with (GEN/'FINAL_READING.txt').open('x',encoding='utf8') as f:f.write('\n'.join(lines)+'\n')
    print(json.dumps(report),flush=True)
if __name__=='__main__':
    if sys.platform=='win32':
        import ctypes
        assert ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    main()
