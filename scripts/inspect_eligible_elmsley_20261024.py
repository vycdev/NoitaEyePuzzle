"""Inspect the best structurally eligible settings from the already completed scalar table."""
import collections,csv,gzip,heapq,itertools,json,time
import verify_elmsley_and_classic_20261024 as verifier
import elmsley_and_classic_20261024 as p
END=time.perf_counter()+300
OUT=p.OUT;GEN=p.GEN

def guard():
    p.guard()
    if time.perf_counter()>END:raise TimeoutError('300 second eligible postprocessing cap')
def main():
    guard();heap=[];buckets=collections.defaultdict(list);total=0;passing=0
    with gzip.open(GEN/'TRIALS.csv.gz','rt',encoding='utf8',newline='') as f:
        reader=csv.reader(f);header=next(reader)
        for row in reader:
            total+=1
            if total%1000000==0:guard();print(json.dumps(dict(stage='eligible_scalar_scan',rows=total)),flush=True)
            if row[6]!='1':continue
            passing+=1;length=int(row[7])
            if len(heap)<50:heapq.heappush(heap,length)
            elif length>=heap[0]:heapq.heapreplace(heap,length)
            floor=heap[0] if len(heap)==50 else -1
            if length>=floor:buckets[length].append(row)
            for key in list(buckets):
                if key<floor:del buckets[key]
    summary=p.load('SUMMARY.json');assert total==summary['totals']['configurations'] and passing==summary['totals']['predicate_passing_configurations']
    rows=list(itertools.chain.from_iterable(buckets.values()));banks={b['id']:b for b in p.load('generated/BANKS.json')['banks']};protocol=p.load('PROTOCOL.json');decks={d['name']:bytes(d['values']) for d in protocol['decks']}
    raw=(p.ROOT/p.INPUT).read_bytes();assert p.sha(raw)==p.INPUT_SHA;messages=json.loads(raw)['messages'];candidates=[]
    for row in rows:
        guard();bank=banks[row[1]];bank['qs']=tuple(bytes(p.operation(range(83),bank['recipe'],k)) for k in bank['k']);r=int(row[3]);timing=row[4];frame=row[5];base=decks[row[2]];texts=[]
        for name in p.NAMES:
            whole=messages[name]['values'];deck=base if frame=='c0_metadata' else base[whole[0]:]+base[:whole[0]]
            v=p.decode_core(p.inverse(deck)[:83],whole[1:],p.bank_groups(bank,r),bank['chars'],r,timing)
            assert v['status']!='UNKNOWN_CAP';v.update(message=name,language_score=p.score(v['text']));texts.append(v)
        result=dict(id=int(row[0]),bank=row[1],deck=row[2],slot=r,timing=timing,frame=frame,predicate_pass=True,decoded_sum=sum(v['decoded'] for v in texts),longest=max(v['decoded'] for v in texts),language_score=round(sum(v['language_score'] for v in texts)/9,8),messages=texts)
        assert result['decoded_sum']==int(row[7]);candidates.append(result)
    candidates.sort(key=lambda c:(-c['decoded_sum'],-c['language_score'],c['id']));chosen=candidates[:50];assert len(chosen)==50
    checks=0
    for c in chosen:
        guard();bank=banks[c['bank']];base=decks[c['deck']]
        for v in c['messages']:
            whole=messages[v['message']]['values'];deck=base if c['frame']=='c0_metadata' else base[whole[0]:]+base[:whole[0]]
            got=verifier.own_decode(bank,deck,whole[1:],c['slot'],c['timing'])
            assert got==(v['matched'],v['decoded'],v['count'],v['text'])
            if v['matched']:assert verifier.replay(bank,deck,v['text'],c['slot'],c['timing'],c['timing']=='before' and v['status']!='COMPLETE')==whole[1:1+v['matched']]
            checks+=1
    p.save('generated/ELIGIBLE_TOP50_CONFIGS.json',chosen)
    p.save('ELIGIBLE_READING.json',dict(completed_utc=p.utc(),status='PASS',reused_scalar_rows=total,eligible_settings=passing,ranking_boundary=heap[0],candidates_recomputed=len(rows),selected_configurations=len(chosen),independent_physical_checks=checks,longest_selected=max(c['longest'] for c in chosen),top_total_inferred=chosen[0]['decoded_sum'],new_configurations_tested=0,ranking='same total inferred length, language score, ID as main run; restrict to both predicates passing',rationale='The global ranking mixes passing and failing settings; this additional reading checks the full top50 restricted to both predicates passing, without a new model, setting or experiment.'))
    lines=[]
    for rank,c in enumerate(chosen,1):
        bank=banks[c['bank']];lines.append(f"{rank} config{c['id']} {bank['recipe']} {bank['map']} sum{c['decoded_sum']} "+' | '.join(repr(m['text'])+('' if m['count']==1 else f" paths{m['count']} forced{m['forced']!r}") for m in c['messages']))
    with (GEN/'ELIGIBLE_READING.txt').open('x',encoding='utf8') as f:f.write('\n'.join(lines)+'\n')
    print(json.dumps(dict(stage='eligible_complete',checks=checks,candidates=len(rows),floor=heap[0])),flush=True)
if __name__=='__main__':
    if p.sys.platform=='win32':
        import ctypes
        assert ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    main()
