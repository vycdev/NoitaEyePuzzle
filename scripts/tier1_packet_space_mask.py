"""97 exact SPACE-at82 necessary source condition; no deck fitting."""
import ast
import hashlib
import json
import random
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/tier1_packet_space_mask_20261016'
OLD=ROOT/'scripts/tier1_equal_packet_hold_deck.py'
OLD_SHA='ee4b556e0f644ce9187240952d314fed9fc5139b12bfd88a1ba02a1d5ff1e215'
FI='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
NAMES=('east1','west1','east2','west2','east3','west3','east4','west4','east5')
ORDER=('east1','west2','west1','east2','east3','west3','east4','west4','east5')


def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
    b=p.read_bytes();return {'path':p.relative_to(ROOT).as_posix(),'bytes':len(b),'sha256':sha(b)}
def save(name,x):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists():raise FileExistsError(p)
    p.write_text(json.dumps(x,ensure_ascii=True,indent=2)+'\n',encoding='utf-8',newline='\n')
def normalize(text,fmt):
    text=unicodedata.normalize('NFC',unicodedata.normalize('NFC',text).upper());letters=set(FI)-{' '}
    if fmt=='L':return ''.join(ch for ch in text if ch in letters)
    return ' '.join(''.join(ch if ch in letters else ' ' for ch in text).split())
def simple_update(deck,r):
    # Valid for r>41: rotate old nonhead tail, put old head at the end.
    return deck[r],deck[r:]+deck[1:r]+deck[:1]


def controls():
    OUT.mkdir(parents=True,exist_ok=True);gen=OUT/'generated';gen.mkdir(exist_ok=True)
    p=gen/'EXECUTED_SOURCE.py';assert not p.exists();p.write_bytes(Path(__file__).read_bytes())
    b=OLD.read_bytes();assert sha(b)==OLD_SHA
    wanted={'update','position_oracle'}
    nodes=[n for n in ast.parse(b.decode('utf-8-sig')).body if isinstance(n,ast.FunctionDef) and n.name in wanted]
    assert {n.name for n in nodes}==wanted
    h={};exec(compile(ast.Module(body=nodes,type_ignores=[]),'old-packet::pure','exec'),h)
    identity=list(range(83));pair_checks=0
    for r in range(1,83):
        emitted,new=h['update'](identity,r)
        assert new==h['position_oracle'](identity,r)
        assert emitted==r and new[0]==r and new[82]==0
        if r>=53:assert (emitted,new)==simple_update(identity,r)
        for r2 in range(1,83):
            assert (new[r2]==0)==(r2==82)
            pair_checks+=1
    deck=identity[:];cycle=[]
    for _ in range(83):
        c,deck=simple_update(deck,81);cycle.append(c)
    assert deck==identity and set(cycle)==set(identity)
    rows=[]
    texts=('THE OLD WORDS TELL A STORY ABOUT THE WORLD AND ITS HIDDEN PLACES ',
           'VANHAT SANAT KERTOVAT MAAILMASTA JA SEN SALAISISTA PAIKOISTA ')
    for k in range(4):
        fmt='S' if k<2 else 'L';rng=random.Random(97300+k)
        text=normalize(texts[k%2]*2,fmt)+FI*2
        # Deliberate leading spaces exercise the two unconstrained events.
        if k==0:text='  '+text
        initial=identity[:];rng.shuffle(initial);deck=initial[:];wire=[];header=None
        for t,ch in enumerate(text):
            r=53+FI.index(ch);fast=simple_update(deck,r);slow=h['update'](deck,r)
            assert fast==slow;wire.append(fast[0]);deck=fast[1]
            if t==14:header=deck[:]
        assert all((wire[t]==wire[t-2])==(text[t]==' ') for t in range(2,len(text)))
        assert all(a!=b for a,b in zip(wire,wire[1:]))
        d=initial[:];plain=[]
        for c in wire:
            r=d.index(c);assert 53<=r<=82;plain.append(FI[r-53]);_,d=simple_update(d,r)
        assert ''.join(plain)==text and d==deck
        replay=[];d=header
        for ch in text[15:]:c,d=simple_update(d,53+FI.index(ch));replay.append(c)
        assert replay==wire[15:]
        rows.append({'seed':97300+k,'language':'EN' if k%2==0 else 'FI','base_format':fmt,
                     'characters':len(text),'correct_mask_events':len(text)-2,
                     'full_given_key_roundtrip':True,'carried_body':True})
    result={'status':'PASS','utc':datetime.now(timezone.utc).isoformat(),'source':pin(Path(__file__)),
            'old_source':pin(OLD),'pure_definitions':sorted(wanted),'whole_old_module_executed':False,
            'all_rank_oracle_checks':82,'previous_current_rank_pairs':pair_checks,
            'large_rank_simplification_checks':30,'rank81_reaches_all83':True,'rows':rows,
            'actual_inputs_opened':0,'blind_fitted_key_credit':0}
    save('CONTROL.json',result);print(json.dumps(result));return result


def window_space_matches(text,length,aba):
    target=sum(1<<t for t in aba);used=((1<<length)-1)^3
    mask=sum(1<<i for i,ch in enumerate(text[:length]) if ch==' ')
    total=len(text)-length+1;count=0;first=[]
    for start in range(total):
        if (mask&used)==target:
            count+=1
            if len(first)<20:first.append(start)
        if start+length<len(text):mask=(mask>>1)|((text[start+length]==' ')<<(length-1))
    return count,first,total


def main():
    control=controls();assert control['status']=='PASS'
    eye=ROOT/'data/derived/messages.json';b=eye.read_bytes()
    assert len(b)==834847 and sha(b)=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    data=json.loads(b)['messages'];wires={name:data[name]['values'][1:] for name in NAMES}
    aba={name:[t for t in range(2,len(w)) if w[t]==w[t-2]] for name,w in wires.items()}
    source=ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt';raw=source.read_bytes()
    assert len(raw)==658382 and sha(raw)=='23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'
    texts={fmt:normalize(raw.decode('utf-8-sig'),fmt) for fmt in ('L','S')}
    assert [len(texts[f]) for f in ('L','S')]==[468256,539802]
    cases=[]
    for fmt,text in texts.items():
        rows=[];reject=False
        for name in ORDER:
            n=len(wires[name])
            if fmt=='L':
                count=0 if aba[name] else len(text)-n+1
                offsets=[];total=len(text)-n+1;executed=0
                method='all literal source characters are nonspace'
            else:
                count,offsets,total=window_space_matches(text,n,aba[name]);executed=total
                method='exact rolling space/nonspace mask, t>=2'
            rows.append({'message':name,'length':n,'required_space_count_after_first2':len(aba[name]),
                         'full_source_windows':total,'executed_mask_comparisons':executed,
                         'compatible_windows':count,'first_offsets':offsets,'method':method})
            if count==0:reject=True;break
        cases.append({'format':fmt,'normalized_length':len(text),'UTF8_sha256':sha(text.encode()),
                      'status':'SOURCE_FORMAT_CONTRADICTED' if reject else 'NECESSARY_ONLY_UNCLEAR',
                      'examined_messages':rows,'unreached_messages':[n for n in ORDER if n not in {r['message'] for r in rows}]})
    result={'status':'NOTHING_FOR_SPACE82_PG7000_MODEL' if all(c['status']=='SOURCE_FORMAT_CONTRADICTED' for c in cases) else 'UNCLEAR_NECESSARY_MASK',
            'utc':datetime.now(timezone.utc).isoformat(),'source':pin(Path(__file__)),
            'inputs':[pin(eye),pin(source)],'ABA_text_indices_zero_based':aba,
            'spaces_equivalence_starts_at':'zero-based c1-text t=2 (original c3); never through c0',
            'cases':cases,'actual_batches':1,'deck_fitting_or_key_search':False,'decrypted_plaintexts':0,
            'blind_key_gate_credit':0,'scope':'SPACE at readrank82; exact packet update; ANY initial deck per message; global whole-PG7000 L or S plaintext-source hypothesis'}
    save('RESULT.json',result)
    save('MANIFEST.json',{'files':[pin(Path(__file__)),pin(OLD),pin(OUT/'generated/EXECUTED_SOURCE.py'),pin(OUT/'CONTROL.json')],
                          'command':'python scripts/tier1_packet_space_mask.py','dependencies':'Python3.12 standard library; pinned old pure packet functions and exact inputs',
                          'regeneration':'fresh result destination; original receipts refuse overwrite'})
    print(json.dumps(result))


if __name__=='__main__':main()
