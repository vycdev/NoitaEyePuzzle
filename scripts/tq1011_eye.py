"""Frozen gated tolerant Eye-menu run. A returned candidate pauses inspection."""
import sys
sys.dont_write_bytecode = True
from tq1011_gate import checkfreeze
from tq1011_campaign import *
from tq1011_certificate import construct
from tol1001_physical import physical_key,encrypt

def class_receipt(h,ct,known,A):
    if len({b[0] for b in h['text']})!=1:return dict(class_id='SINGLE_RETURNED_WITNESS',leading_choices=[])
    rs,_,moves = physical_key('M61_A4',h['w'],h['q'],A)
    a = h['text'][0][0];choices = []
    for beta in range(A):
        if moves[beta][rs[beta]]!=moves[a][rs[a]]:continue
        built,_ = construct(h,beta,A)
        assert encrypt('M61_A4',built['w'],built['q'],built['text'],A)==ct
        cc = corrections(built['text'],known,A,True)
        paid = [sum(c[4] for c in cc if c[0]==b) for b in range(9)]
        choices.append(dict(letter=ABC[A][beta],letter_id=beta,key_sha256=digest([built['w'],built['q']]),
                            within_crib_budget=max(paid)<=1,paid_path_totals=paid))
    return dict(class_id='1008_LEADING',keyword=h['w'],leading_choices=choices,
                fixed_suffix_sha256=digest([b[1:] for b in h['text']]))

def main():
    clock('stage4_eye_before');f = checkfreeze();allowed = read(R/'GATE_RESULT1011.json')['authorized']
    assert allowed,'NO_GATE_NO_EYE_ACCESS'
    access = R/'EYE_ACCESS1011.json';resume = '--resume-reviewed' in sys.argv
    if resume:
        review = read(R/'CANDIDATE_REVIEW1011.json')
        assert review['all_full_bodies_inspected'] and not review['readable']
        assert sha(G/'EYE_INPUT1011.json')==read(R/'EYE_INPUT_SEAL1011.json')['sha256']
        ct = read(G/'EYE_INPUT1011.json')['ciphertext'];arms = read(R/'EYE_RESULT1011.json')['arms']
        drafts = read(G/'REQUEST_DRAFT_1011_FULL.json')
    else:
        assert not access.exists(),'NO_SECOND_PUBLISHED_INPUT_READ'
        write(access,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),raw_reads=1,
            source='data/derived/messages.json',allowed=allowed,gate_sha256=sha(R/'GATE_RESULT1011.json'),
            freeze_sha256=sha(R/'EYE_RUN1011.json'),
            prediction='Does the frozen e1natural-menu crib consumer admit a complete legal candidate after fresh recovery controls?',
            already_exposed='all9lengths/opening forks/83labels/no doubles/copied-block summaries/previous exact-menu emptiness; no heldout claim'))
        raw = (ROOT/'data/derived/messages.json').read_bytes()
        expected = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
        assert hashlib.sha256(raw).hexdigest()==expected
        data = json.loads(raw)['messages'];names = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
        ct = [data[n]['values'][1:] for n in names];validate_framing(ct)
        assert len(set(sum(ct,[])))==83 and all(x!=y for b in ct for x,y in zip(b,b[1:]))
        write(G/'EYE_INPUT1011.json',dict(ciphertext=ct,source_sha256=expected))
        write(R/'EYE_INPUT_SEAL1011.json',dict(sha256=sha(G/'EYE_INPUT1011.json'),raw_reads=1))
        arms,drafts = [],[]
    for j,A in enumerate([27,30]):
        if A not in allowed or any(a['A']==A for a in arms):continue
        clock('stage4_eye_arm_before',A=A);start = time.monotonic()
        real,decoy = menus(A);rows,certs,nulljobs = [],[],[];halt = None
        def fits():
            return time.monotonic()-start+60<=1800 and elapsed()+60<11700 and elapsed()+60+300<12000
        for i in range(4):
            nul,cert = null904(ct,1011900000+4*j+i);assert nul is not None,cert
            certs.append(cert)
            indices = random.Random(1011910000+100*j+i).sample(range(len(real)),100)
            for k in indices:nulljobs.append(dict(name=f'EYE_A{A}_null{i}_m{k:04d}',kind='null',index=k,ct=nul,crib=crib(real[k],A)))
        write(R/f'EYE_NULL_CERTIFICATES1011_{A}.json',certs)
        write(G/f'EYE_A{A}_null_jobs.json',nulljobs)
        for job in nulljobs:
            if not fits():halt='ARM_OR_TASK_TIME_LIMIT_DURING_NULLS';break
            s,h = call(job['name'],A,job['ct'],job['crib'],e=1,orth=True,cap=60)
            rows.append(dict(kind='null',index=job['index'],**s))
            if s['status']!='EMPTY' or not s['exhaustive']:halt='EYE_PARENT_NULL_NOT_EXHAUSTIVE_EMPTY';break
        seal(f'EYE_A{A}_NULLS',rows)
        menu = ([dict(kind='real',index=i,rank=i+1,entry=x) for i,x in enumerate(real)]+
                [dict(kind='decoy',index=i,rank=len(real)+i+1,entry=x,
                      group=('D1' if i<1000 else 'D2') if A==27 else 'decoy') for i,x in enumerate(decoy)])
        done = 0;candidate = []
        if halt is None:
            for item in menu:
                if not fits():halt='ARM_OR_TASK_TIME_LIMIT_DURING_MENU';break
                name = f'EYE_A{A}_{item["kind"]}_m{item["index"]:04d}';known = crib(item['entry'],A)
                s,h = call(name,A,ct,known,e=1,orth=True,cap=60)
                rows.append(dict(kind=item['kind'],index=item['index'],rank=item['rank'],entry_id=item['entry'].get('id'),**s));done += 1
                if h:
                    for z in h:
                        candidate.append(dict(call=name,entry=item,full_key=dict(w=z['w'],q=z['q']),
                            complete_text=[''.join(ABC[A][a] for a in b) for b in z['text']],
                            corrected_crib=z['corrections'],paid_positions=[c for c in z['corrections'] if c[4]],
                            paid_path_totals=z['errors'],equivalence_class=class_receipt(z,ct,known,A)))
                    write(G/f'EYE_CANDIDATES1011_{A}.json',candidate)
                    halt='CANDIDATE_NEEDS_FULL_BODY_REVIEW';break
        seal(f'EYE_A{A}',rows)
        remaining = menu[done:]
        drafts.append(dict(A=A,unsubmitted=True,reason=halt,remaining_null_calls=len(nulljobs)-sum(s['kind']=='null' for s in rows),
            remaining_real=sum(s['kind']=='real' for s in remaining),remaining_decoy=sum(s['kind']=='decoy' for s in remaining),
            remaining_exact_ranks=[dict(kind=x['kind'],index=x['index'],rank=x['rank'],entry_id=x['entry'].get('id')) for x in remaining],
            capped_submitted_ranks=[dict(name=s['name'],kind=s['kind'],index=s['index'],rank=s['rank']) for s in rows if s['kind']!='null' and not s['exhaustive']],
            same_frozen_settings=True))
        arm = dict(A=A,status=halt or 'EYE_EMPTY',e=1,
            **{kind+'_calls':sum(s['kind']==kind for s in rows) for kind in ['real','decoy','null']},
            **{kind+'_keys':sum(s['hits'] for s in rows if s['kind']==kind) for kind in ['real','decoy','null']},
            caps=sum(not s['exhaustive'] for s in rows),menu_complete=done==len(menu),wall_seconds=time.monotonic()-start,
            candidate_packet=str(G/f'EYE_CANDIDATES1011_{A}.json') if candidate else None,
            decoy_hit_entries=sum(s['kind']=='decoy' and s['hits']>0 for s in rows))
        arm['decoy_hit_rate'] = arm['decoy_hit_entries']/arm['decoy_calls'] if arm['decoy_calls'] else None
        if A==27:
            arm['decoy_groups'] = {tag:dict(calls=sum(s['kind']=='decoy' and lo<=s['index']<hi for s in rows),
                    hit_entries=sum(s['kind']=='decoy' and lo<=s['index']<hi and s['hits']>0 for s in rows))
                    for tag,lo,hi in [('D1',0,1000),('D2',1000,1100)]}
        arms.append(arm);write(R/'EYE_RESULT1011.json',dict(arms=arms))
        write(G/'REQUEST_DRAFT_1011_FULL.json',drafts)
        write(R/'REQUEST_DRAFT_1011.json',dict(unsubmitted=True,arms=[{k:v for k,v in d.items() if k!='remaining_exact_ranks'} for d in drafts],
            bulk_path=str((G/'REQUEST_DRAFT_1011_FULL.json').relative_to(ROOT)),bulk_sha256=sha(G/'REQUEST_DRAFT_1011_FULL.json')))
        clock('stage4_eye_arm_checkpoint',**arm)
        if candidate:break
    clock('stage4_eye_checkpoint',arms=arms)

if __name__ == '__main__':main()
