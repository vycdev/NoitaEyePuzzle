"""Fresh natural-prose software power, complete affine sets, procedural seals."""
from cy1135_engine import *
from cy1135_source import source,fetch_books
from cy1135_language import language_prepare,select_complete,strict_null

def main():
 clock('power_protocol_before',concurrent_numerical_workers=2)
 members_=read(G/'grammar_members.json');draws=[]
 for case in range(2):
  seed=1135100000+case;rng=random.Random(seed);member=members_[rng.randrange(len(members_))];key=[rng.randrange(1,83),rng.randrange(83)];draws.append(dict(case=case,seed=seed,member=member,key_commitment=hashlib.sha256(json.dumps(key).encode()).hexdigest()))
 write(R/'POWER_PROTOCOL1135.json',dict(before_new_books_and_plants=True,draws=draws,source='First25000A27characters from first2eligible reserved English books; same fixed-base natural parity-bridge source as frozen grammar. No source or key redraw. Two fresh seeds1135100000-1. Consumer fixed design, every6806affine tuple.',null_seeds=list(range(1135150000,1135150004)),null_law='Unchanged strict1084:4character blocks in unlocked intervals; all detected spans and borders,first49,forks,histograms,no doubles locked;>=30changes and nonrename;10000attempts.',cap_seconds_per_call=30,workers_at_most=2,threads_each=1,success='Both true keys retained in complete legal sets; all4strict null complete sets empty. Selected text accuracy and A27v3reported but this is software power,not owner gate.',selection='Unchanged SELECTOR1076; A27v3unchangedreport. All6outputsandselectionssealbeforegrading.',Eye_reads=0))
 checkpoint('stage2 freeze fresh random-member software power before prose sources');build();language_prepare();books=fetch_books();inputs=[]
 for case,book in enumerate(books):
  seed=1135100000+case;rng=random.Random(seed);member=members_[rng.randrange(len(members_))];key=[rng.randrange(1,83),rng.randrange(83)];corpus=(ROOT/book['normalized']['path']).read_text()[:25000];pt,prov=source(corpus,seed);assert pt is not None,prov
  ct=native_encode(member['family'],member['mask'],key,pt);assert ct==literal(member['family'],member['mask'],key,pt);ip=G/f'inputs/power_plant_{case}.json';ap=G/f'answers/power_plant_{case}.json';write(ip,dict(ciphertext=ct));write(ap,dict(seed=seed,book=book['book'],member=member,key=key,plaintext=pt,provenance=prov));inputs.append(dict(case=case,kind='plant',seed=seed,member=member,input=pin(ip),answer_commitment=pin(ap)))
 for case in range(4):
  parent=inputs[case%2];ct=read(ROOT/parent['input']['path'])['ciphertext'];seed=1135150000+case;child,cert=strict_null(ct,seed);ip=G/f'inputs/power_null_{case}.json';cp=R/f'POWER_NULL_{case}_CERT1135.json';write(ip,dict(ciphertext=child));write(cp,cert);inputs.append(dict(case=case,kind='null',seed=seed,parent=case%2,member=parent['member'],input=pin(ip),certificate=pin(cp)))
 write(R/'POWER_INPUTS1135.json',dict(before_calls=True,inputs=inputs));checkpoint('stage2 fresh prose plants and four strict null commitments before consumer calls')
 outputs=[]
 for row in inputs:
  ct=read(ROOT/row['input']['path'])['ciphertext'];m=row['member'];rec,solutions=census(m['family'],m['mask'],ct,f'power_{row["kind"]}_{row["case"]}');selection,chosen=select_complete(rec,solutions);sp=G/f'outputs/power_{row["kind"]}_{row["case"]}.selected.json';write(sp,dict(selection=selection,candidate=chosen));outputs.append(dict(case=row['case'],kind=row['kind'],member=m,call=rec,selection=selection,selected=pin(sp)))
 write(R/'POWER_OUTPUT_SEAL1135.json',dict(before_grading_answers=True,outputs=outputs,inputs=pin(R/'POWER_INPUTS1135.json'),qualification='Procedural same-executor sealing; no claim of OS isolation. Native consumer receives only ciphertext and public tables.'))
 checkpoint('stage2 seal all six complete outputs and selections before power grading')
 grades=[];allkeys=[]
 for row in outputs:
  label=f'power_{row["kind"]}_{row["case"]}';packet=read(G/f'inputs/{label}.json')['ciphertext'];obj=read(ROOT/row['call']['output']['path']);m=row['member']
  for sol in obj['solutions']:
   assert literal(m['family'],m['mask'],sol['key'],sol['plaintext'])==packet;allkeys.append(dict(label=label,key=sol['key'],characters=sum(map(len,sol['plaintext']))))
  if row['kind']=='plant':
   answer=read(G/f'answers/{label}.json');chosen=read(ROOT/row['selected']['path'])['candidate'];retained=any(s['key']==answer['key'] and s['plaintext']==answer['plaintext'] for s in obj['solutions']);correct=0 if chosen is None else sum(a==b for a,b in zip(sum(chosen['plaintext'],[]),sum(answer['plaintext'],[])));grades.append(dict(case=row['case'],member=m['id'],true_key_retained=retained,selected_correct=correct,total=1027,exact=correct==1027,passed=retained and row['call']['status']=='COMPLETE'))
 nulls=[row for row in outputs if row['kind']=='null'];empty=all(row['call']['status']=='COMPLETE' and row['call']['keys']==0 for row in nulls);powered=all(g['passed'] for g in grades) and empty
 write(R/'POWER1135.json',dict(status='POWERED' if powered else 'UNPOWERED',plants=grades,strict_nulls=len(nulls),complete_empty_nulls=sum(row['call']['status']=='COMPLETE' and row['call']['keys']==0 for row in nulls),all_returned_keys_literal_reencrypt=allkeys,owner_gate_credit=0,Eye_reads=0))
 clock('power_complete',status='POWERED' if powered else 'UNPOWERED',concurrent_numerical_workers=2);checkpoint('stage2 evaluate sealed natural-prose software power and exact re-encryption')
if __name__=='__main__':main()
