"""Exact replay of saved step170 calibration170000102, including its walk."""
from common import *
from objective import SourcePrior, old, number, legal
from classes170 import Walk, canonical, class_hash, accuracy, make_endpoint, LENGTHS
def main():
    clock('before_stage0')
    tag=170000102;p=old.params(11);packet,answer=old.plant(p,tag)
    saved_packet=json.loads((HIST/f'generated/calibration/input_{tag}.json').read_text())
    saved_answer=json.loads((HIST/f'generated/calibration/answer_{tag}.json').read_text())
    # JSON roundtrip matches tuple/list serialization in historical files.
    assert json.loads(json.dumps(packet))==saved_packet
    assert answer==saved_answer
    expected=json.loads((HIST/f'generated/calibration/controls_{tag}.json').read_text())
    summary=next(r for r in json.loads((HIST/'CLASS_CALIBRATION.json').read_text())['cases'] if r['case']==tag)
    prior=SourcePrior(p);score,pt=prior.evaluate(answer['key'],packet['ciphertext']);assert score==summary['true_score']
    walk=Walk(answer['key'],packet['ciphertext'],tag,'calibration');rows=[];seen=set();classes=set();attempts=0
    while len(classes)<32:
        L=LENGTHS[attempts%5];k,q=walk.endpoint(L,time.monotonic()+60);attempts+=1
        if canonical(q)==canonical(pt):continue
        sig=class_hash(q)
        if (sig,L) in seen:continue
        seen.add((sig,L));classes.add(sig);s,d=prior.evaluate(k,packet['ciphertext'])
        assert d==q and legal(k) and old.encode(k,q)==packet['ciphertext']
        rows.append({**make_endpoint(k,q,pt,L,len(rows)),'score':number(s),'true_minus_wrong':number(score-s),'true_score':score,**accuracy(q,pt,p['a'])})
    assert rows==expected,'scores, witnesses, or distances differ'
    scores=[float(r['score']) for r in rows]
    rank=1+sum(s>score for s in scores);assert rank==1
    bookpins=[]
    for r in pins():
        path=DATA/r['path'];assert digest(path)==r['sha256'];assert path.stat().st_size==r['bytes'];bookpins.append(r)
    save('BOOK_PINS.json',dict(data_root=str(DATA),books=bookpins))
    save('STAGE0_REPLAY.json',dict(reading='PASS',case=tag,true_score=score,best_wrong=max(scores),true_rank=rank,exact_rows=len(rows),distinct_wrong_classes=len(classes),input_exact=True,answer_exact=True,witnesses_scores_ranks_exact=True,walk_counters=walk.counters(),nine_book_pins_exact=True,checkpoint=clock('stage0_checkpoint')))
    print(json.dumps(load('STAGE0_REPLAY.json')))
if __name__=='__main__':main()
