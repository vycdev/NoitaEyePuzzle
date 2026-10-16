#!/usr/bin/env python3
"""78: eight literal D0, Q=3i, stationary arbitrary small letter cuts."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/tier1_lore_fixedhold3_20261016'
PACK='results/tier1_tablet_affine_20261016/generated/MODELS.json'
WIRE='data/derived/messages.json'
PINS={PACK:'d6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
      WIRE:'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
WORDS=['LUMIKKI','KOLMISILM\u00c4','NOITA','SAMPO','KALEVALA','V\u00c4IN\u00c4M\u00d6INEN','ILMARINEN','LOUHI']
ALPHABETS=['ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
           'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?','ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?']
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS=[98,102,117,101,136,123,118,119,113]
MASKS=[98,24,24,15,15,15,20,20,20]
EN='THESE ARE THE SECRETS OF THE WORLD THE EYES SEE THE LIGHT AND THE DARK THE WORDS ARE HIDDEN IN THE BOOK READ THEM AND REMEMBER THE WAY HOME '
FI='T\u00c4M\u00c4 ON MAAILMAN SALAISUUS SILM\u00c4T N\u00c4KEV\u00c4T VALON JA PIMEYDEN SANAT OVAT KIRJASSA LUE NE JA MUISTA TIE KOTIIN '
Q=[3*i%83 for i in range(83)]
DEADLINE=datetime(2026,10,16,14,30,tzinfo=timezone.utc)


def sha(raw): return hashlib.sha256(raw).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat()
def save(name,value):
    p=OUT/name; assert not p.exists(),p
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode())
def load(path,inputs):
    raw=(ROOT/path).read_bytes(); assert sha(raw)==PINS[path],path
    inputs.append({'path':path,'bytes':len(raw),'SHA256':sha(raw)})
    return json.loads(raw)
def cycle_lengths():
    unseen=set(range(83)); lengths=[]
    while unseen:
        start=min(unseen); x=start; cycle=[]
        while x not in cycle:
            cycle.append(x); unseen.remove(x); x=Q[x]
        assert x==start; lengths.append(len(cycle))
    return sorted(lengths)
def books():
    rows=[]
    for i,word in enumerate(WORDS,1):
        normalized=unicodedata.normalize('NFC',word).upper()
        deck=list(dict.fromkeys([ord(c)%83 for c in normalized]+list(range(83))))
        assert len(deck)==83 and sorted(deck)==list(range(83))
        rows.append({'id':f'K{i:04d}','word':normalized,'deck':deck,
                     'deck_SHA256':sha(json.dumps(deck,separators=(',',':')).encode())})
    assert len({tuple(r['deck']) for r in rows})==8
    return rows
def encrypt(text,initial,actions):
    deck=list(initial); cards=[]
    for ch in text:
        j=actions[ch]; assert 1<=j<=82
        cards.append(deck[j]); deck[0],deck[j]=deck[j],deck[0]
        deck=[deck[q] for q in Q]
    return cards
def trace(cards,initial,check_positions=False):
    deck=list(initial); cuts=[]; positions=[None]*83
    for p,c in enumerate(deck): positions[c]=p
    for t,c in enumerate(cards,1):
        j=deck.index(c)
        if check_positions: assert positions[c]==j
        if j==0: return {'status':'INVALID_HOLD','at_c':t,'cuts':cuts}
        cuts.append(j); deck[0],deck[j]=deck[j],deck[0]
        deck=[deck[q] for q in Q]
        if check_positions:
            # Inverse gather: old position p moves to28*p modulo83 after the swap.
            positions=[28*(j if p==0 else 0 if p==j else p)%83 for p in positions]
            assert all(deck[p]==c for c,p in enumerate(positions))
    return {'status':'COMPLETE','cuts':cuts,'support':len(set(cuts))}
def learn(cuts,text):
    cut_char={}; char_cut={}
    for t,(j,ch) in enumerate(zip(cuts,text,strict=True),1):
        if j in cut_char and cut_char[j]!=ch: return {'status':'CUT_TWO_LETTERS','at_c':t}
        if ch in char_cut and char_cut[ch]!=j: return {'status':'LETTER_TWO_CUTS','at_c':t}
        cut_char[j]=ch; char_cut[ch]=j
    return {'status':'PARTIAL_MEANING_TABLE','cut_char':cut_char,'char_cut':char_cut}
def spans(arrays):
    result=[]
    for m,array in enumerate(arrays):
        start=None
        for t in range(MASKS[m],len(array)+1):
            ch=array[t] if t<len(array) else None
            if ch is not None and start is None: start=t
            elif ch is None and start is not None:
                result.append({'message':NAMES[m],'start_c':start+1,'end_c':t,'text':''.join(array[start:t])}); start=None
    return result
def control_texts(source,alphabet,fi):
    prose=''.join(c for c in (FI if fi else EN) if c in alphabet)
    group=source[:15]+'SALAINEN'; texts=[]
    for m,n in enumerate(LENGTHS):
        if m==0: text=source
        else:
            prefix=source[:24] if m in (1,2) else group[:20] if m>=6 else source[:15]
            at=m*13%len(prose); tail=prose[at:]+prose[:at]
            text=(prefix+tail*8)[:n]
        assert len(text)==n and set(text)<=set(alphabet); texts.append(text)
    return texts
def prepare():
    assert datetime.now(timezone.utc)<DEADLINE and cycle_lengths()==[1,41,41]
    assert all(Q[28*i%83]==i for i in range(83))
    inputs=[]; sources=load(PACK,inputs); keys=books(); controls=[]; total=coverage=good=0
    for index,(seed,alphabet,src) in enumerate(zip(range(78300,78304),ALPHABETS,sources[:4],strict=True)):
        rng=random.Random(seed); deck=list(range(83)); rng.shuffle(deck)
        actions=dict(zip(alphabet,rng.sample(range(1,83),len(alphabet)),strict=True))
        texts=control_texts(src['text'],alphabet,index%2==1); cuts=[]; streams=[]
        for text in texts:
            cards=encrypt(text,deck,actions); result=trace(cards,deck,True)
            assert result['status']=='COMPLETE' and result['cuts']==[actions[ch] for ch in text]
            reverse={j:ch for ch,j in actions.items()}; decoded=''.join(reverse[j] for j in result['cuts'])
            assert decoded==text and encrypt(decoded,deck,actions)==cards
            assert all(a!=b for a,b in zip(cards,cards[1:])); total+=len(text)
            cuts.append(result['cuts']); streams.append(cards)
        mapping=learn(cuts[0],src['text']); assert mapping['status']=='PARTIAL_MEANING_TABLE'
        arrays=[[mapping['cut_char'].get(j) for j in row] for row in cuts]
        assert all(ch is None or ch==texts[m][t] for m,array in enumerate(arrays) for t,ch in enumerate(array))
        fragments=spans(arrays); novel=sum(len(s['text']) for s in fragments)
        longest=max((len(s['text']) for s in fragments),default=0)
        useful=novel>=24 and longest>=12; good+=useful
        text=''.join(rng.choice(alphabet) for _ in range(20000)); cards=encrypt(text,deck,actions)
        result=trace(cards,deck,True); assert result['status']=='COMPLETE'
        assert result['cuts']==[actions[c] for c in text] and len(set(cards))==83
        assert all(a!=b for a,b in zip(cards,cards[1:])); coverage+=len(cards)
        controls.append({'seed':seed,'alphabet':alphabet,'status':'PASS','known_source':src['id'],
                         'known_cut_meanings':len(mapping['cut_char']),'correct_novel_characters':novel,
                         'longest_novel_span':longest,'usefulness_pass':useful,'coverage_labels':83})
    assert trace([0],list(range(83)))['status']=='INVALID_HOLD'
    assert learn([1,1],'AB')['status']=='CUT_TWO_LETTERS'
    assert learn([1,2],'AA')['status']=='LETTER_TWO_CUTS'
    generated=OUT/'generated'; generated.mkdir(parents=True,exist_ok=True)
    snapshot=generated/'EXECUTED_SOURCE.py'; assert not snapshot.exists(); snapshot.write_bytes(Path(__file__).read_bytes())
    save('PUBLIC_BOOKS.json',keys)
    status='PASS' if good>=3 else 'STOP_USEFULNESS_GATE'
    save('CONTROL.json',{'status':status,'timestamp':now(),'inputs':inputs,'controls':controls,
                         'full_given_key_reencrypted_events':total,'independent_coverage_state_events':coverage,
                         'cycle_lengths':cycle_lengths(),'negative_toys':3,'usefulness_passes':good,
                         'required_passes':3,'Eye_payload_accesses':0,'blind_full_key_recovery_credit':0})
    save('PREPARE.json',{'status':status,'timestamp':now(),'source_SHA256':sha(Path(__file__).read_bytes()),
                         'books_SHA256':sha((OUT/'PUBLIC_BOOKS.json').read_bytes()),'actual_cap_seconds':120})
    print((OUT/'CONTROL.json').read_text(encoding='utf-8'))
def prepared():
    prep=json.loads((OUT/'PREPARE.json').read_bytes()); assert prep['status']=='PASS'
    assert prep['source_SHA256']==sha(Path(__file__).read_bytes())
    assert (OUT/'generated/EXECUTED_SOURCE.py').read_bytes()==Path(__file__).read_bytes()
    raw=(OUT/'PUBLIC_BOOKS.json').read_bytes(); assert sha(raw)==prep['books_SHA256']
    return json.loads(raw)
def actual():
    assert datetime.now(timezone.utc)<DEADLINE
    keys=prepared(); inputs=[]; packet=load(WIRE,inputs)['messages']; first=packet['east1']['values'][1:]
    assert len(first)==98
    start=time.monotonic(); trials=[]; readings=[]; detailed=[]; sources=None; others=0; source_trials=0
    for key in keys:
        result=trace(first,key['deck']); row={'key':key['id'],'word':key['word'],'E1':result}
        if result['status']=='COMPLETE' and result['support']<=34:
            allcuts=[result['cuts']]; valid=True
            for name in NAMES[1:]:
                item=trace(packet[name]['values'][1:],key['deck']); others+=1
                if item['status']!='COMPLETE': valid=False; break
                allcuts.append(item['cuts'])
            if valid:
                union=len(set(j for a in allcuts for j in a)); row['union_support']=union
                if union<=34:
                    if sources is None: sources=load(PACK,inputs)
                    row['source_status_counts']=Counter()
                    for src in sources:
                        mapping=learn(allcuts[0],src['text']); source_trials+=1
                        row['source_status_counts'][mapping['status']]+=1
                        if mapping['status']=='PARTIAL_MEANING_TABLE':
                            arrays=[[mapping['cut_char'].get(j) for j in a] for a in allcuts]
                            fragments=spans(arrays)
                            eligible=[len(a) for a in ALPHABETS if len(a)>=union and set(src['text'])<=set(a)]
                            detailed.append({'key':key['id'],'source':src['id'],'eligible_membership_sizes':eligible,
                                             'mapping':mapping,'arrays':arrays})
                            readings.extend({'key':key['id'],'source':src['id'],**s} for s in fragments)
        trials.append(row)
        assert time.monotonic()-start<120
    save('TRIALS.json',trials); save('READING_SPANS.json',readings)
    bulk=OUT/'generated/MEANING_PROJECTIONS.json.gz'; assert not bulk.exists()
    bulk.write_bytes(gzip.compress(json.dumps(detailed,ensure_ascii=False).encode(),mtime=0))
    save('RESULT.json',{'status':'NO_SMALL_INVENTORY_BOOK' if all(r['E1'].get('support',83)>34 or r['E1']['status']!='COMPLETE' for r in trials) else 'CHECK_SOURCE_RESULTS',
                        'timestamp':now(),'elapsed_seconds':time.monotonic()-start,'inputs':inputs,
                        'literal_books':len(trials),'Q_cycle_lengths':cycle_lengths(),
                        'E1_cut_supports':[r['E1'].get('support') for r in trials],
                        'other_message_trajectories':others,'actual_source_trials':source_trials,
                        'meaning_tables':len(detailed),'reading_spans':len(readings),
                        'fitted_solver_runs':0,'full_key_plaintext_reencryption_credit':0,'SIGNAL':False})
    print((OUT/'RESULT.json').read_text(encoding='utf-8'))
def check():
    keys=prepared(); inputs=[]; cards=load(WIRE,inputs)['messages']['east1']['values'][1:]
    trials=json.loads((OUT/'TRIALS.json').read_bytes()); events=0
    for key,row in zip(keys,trials,strict=True):
        positions=[key['deck'].index(c) for c in range(83)]; cuts=[]
        for card in cards:
            j=positions[card]
            if j==0: break
            cuts.append(j); positions=[28*(j if p==0 else 0 if p==j else p)%83 for p in positions]; events+=1
        assert cuts==row['E1']['cuts']
        assert row['E1']['status']=='COMPLETE' and len(set(cuts))==row['E1']['support']>34
    save('ROOT_CHECK.json',{'status':'PASS','source_SHA256':sha(Path(__file__).read_bytes()),
                            'independent_position_scatter_events':events,'literal_support_certificates':len(trials),
                            'new_key_source_trials':0})
    print((OUT/'ROOT_CHECK.json').read_text())


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('mode',choices=('prepare','actual','check'))
    {'prepare':prepare,'actual':actual,'check':check}[parser.parse_args().mode]()
