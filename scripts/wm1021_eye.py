"""Conditional one-shot frozen-menu puzzle run after a fresh owner gate."""
from wm1021_common import *
from wm1021_designs import invert
from wm1021_search import call
from wm1021_regenerate import strong

def main():
    from wm1021_gate import published
    published();assert read(R/'GATE_RESULT1021.json')['passed']
    assert not(G/'EYE_STARTED1021.json').exists(),'No second Eye attempt'
    proto=read(R/'EYE_RUN1021.json');gate=read(R/'GATE1021.json')
    assert sha(G/'EYE_MENU1021.json')==proto['mapped_menu_sha256']
    assert sha(G/'gated')==gate['binary_sha256']and sha(G/'tables/A27.actions')==gate['table_sha256']
    beginning=clock('stage4_eye_before');start=beginning['conservative_machine_seconds']
    write(G/'EYE_STARTED1021.json',dict(utc=beginning['utc'],protocol_sha256=sha(R/'EYE_RUN1021.json')))
    packet=Path(read(R/'PINS1021.json')['pins']['packet_hash_only']['path'])
    assert sha(packet)==proto['packet_sha256']
    raw=read(packet);parent=raw['ciphertext'];validate_framing(parent)
    assert sum(map(len,parent))==1027 and set(sum(parent,[]))==set(range(83))
    write(G/'EYE_INPUT1021.json',dict(ciphertext=parent,packet_sha256=sha(packet)))
    menu=read(G/'EYE_MENU1021.json');nulls=[];certs=[]
    for i,seed in enumerate(proto['null_seeds']):
        null=strong(parent,seed);nulls.append(null);write(G/f'EYE_NULL1021_{i}.json',dict(ciphertext=null,seed=seed))
        certs.append(dict(i=i,seed=seed,parent_sha256=digest(parent),null_sha256=digest(null),
            both_first_bodies_fixed=null[:2]==parent[:2],all18_pairs=True,histograms=True,no_doubles=True,
            changed=sum(a!=b for a,b in zip(sum(parent,[]),sum(null,[])))))
        assert certs[-1]['changed']>=30
    write(R/'EYE_NULL_CERTIFICATES1021.json',certs)
    summaries=[];parent_rows=[];null_complete=True;reason=None;candidate=None
    def room():
        now=clock('eye_budget_check')
        return now['conservative_machine_seconds']+80<min(start+2400,12000)and now['awake_seconds']+80<12900
    for i,null in enumerate(nulls):
        for index in proto['null_real_menu_zero_based_indices'][i]:
            if not room():null_complete=False;reason='TIME_LIMIT_DURING_NULL_CONTROLS';break
            entry=menu[index];tag=f'EYE_NULL{i}_R{entry["rank"]:04}'
            s,h=call(tag,'gated',null,entry['crib'],27,cap=60,e=1,orth=True,limit=1)
            summaries.append(s)
            if s['status']!='EMPTY':null_complete=False;reason='NULL_KEY_OR_UNRESOLVED_CAP';break
        if not null_complete:break
    if null_complete:
        from wm1021_physical import decode,encrypt
        for entry in menu:
            if not room():reason='FROZEN_EYE_OR_TASK_MACHINE_LIMIT';break
            tag=f'EYE_PARENT_R{entry["rank"]:04}'
            s,h=call(tag,'gated',parent,entry['crib'],27,cap=60,e=1,orth=True,limit=1)
            s.update(rank=entry['rank'],kind=entry['kind'],id=entry['id']);summaries.append(s);parent_rows.append(s)
            if h:
                key=h[0];pt=decode('M61_A4',key['w'],key['q'],parent,27)
                assert pt is not None and encrypt('M61_A4',key['w'],key['q'],pt,27)==parent
                original=[invert(row,proto['design'])for row in pt]
                candidate=dict(rank=entry['rank'],kind=entry['kind'],key=key,encipher_order=pt,original_order=original,
                    text=[''.join(ABC[27][a]for a in row)for row in original],physical_reencryption=True,
                    review='CANDIDATE_PENDING_FULL_BODY_READABILITY_REVIEW')
                write(G/'EYE_CANDIDATE1021.json',candidate);reason='CANDIDATE_REQUIRES_REVIEW';break
    completed={s['rank']for s in parent_rows};remaining=[dict(rank=e['rank'],kind=e['kind'],id=e['id'],crib_sha256=digest(e['crib']))for e in menu if e['rank']not in completed]
    write(G/'REQUEST_DRAFT_1021.json',dict(unsubmitted=True,protocol_sha256=sha(R/'EYE_RUN1021.json'),remaining=remaining,
        capped=[dict(rank=s['rank'],input_sha256=s['input_sha256'],output_sha256=s['output_sha256'])for s in parent_rows if s['status']=='UNKNOWN']))
    write(R/'REQUEST_DRAFT_1021.json',dict(unsubmitted=True,original_menu_sha256=proto['original_menu_sha256'],mapped_menu_sha256=proto['mapped_menu_sha256'],
        bulk_sha256=sha(G/'REQUEST_DRAFT_1021.json'),remaining=len(remaining),
        ranges_by_kind={kind:[e['rank']for e in remaining if e['kind']==kind]for kind in ['real','D1','D2']},
        reason=reason,not_a_submitted_or_authorized_repeat=True))
    write(R/'EYE_OUTPUT_SEAL1021.json',dict(outputs=[dict(tag=s['tag'],sha256=s['output_sha256'])for s in summaries],
        candidate_sha256=sha(G/'EYE_CANDIDATE1021.json')if candidate else None))
    counts={kind:sum(s.get('kind')==kind for s in parent_rows)for kind in ['real','D1','D2']}
    status='EYE_CANDIDATE'if candidate else'EYE_EMPTY'if len(parent_rows)==len(menu)and all(s['status']=='EMPTY'for s in parent_rows)else'EYE_INCOMPLETE'if null_complete else'EYE_NOT_RUN_NULLS_INCOMPLETE'
    write(R/'EYE_RESULT1021.json',dict(status=status,parent_calls=len(parent_rows),by_kind=counts,
        parent_keys=sum(s['witnesses']for s in parent_rows),parent_caps=sum(s['status']=='UNKNOWN'for s in parent_rows),
        null_calls=sum(s['tag'].startswith('EYE_NULL')for s in summaries),null_keys=sum(s['witnesses']for s in summaries if s['tag'].startswith('EYE_NULL')),
        null_caps=sum(s['status']=='UNKNOWN'for s in summaries if s['tag'].startswith('EYE_NULL')),four_null_sweeps_complete=null_complete,
        remaining=len(remaining),reason=reason,readability_review_required=bool(candidate)))
    clock('stage4_eye_checkpoint',status=status,parent_calls=len(parent_rows),remaining=len(remaining))
    if candidate:print('EYE_CANDIDATE1021_REQUIRES_IMMEDIATE_FULL_BODY_REVIEW',flush=True)
if __name__=='__main__':main()
