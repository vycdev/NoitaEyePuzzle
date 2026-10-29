"""Book-metadata adapter: preserve sealed code/packets, finish frozen summaries."""
import collections,datetime as dt,json,random,sys
from pathlib import Path
sys.dont_write_bytecode=True
import run as R

def bookid(row):return row['book']['id']

def seal_correction():
    R.verify_pins();R.clock('Stage4 book metadata correction before')
    R.save('IMPLEMENTATION_CORRECTION.json',{'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'error':'Frozen run.py confirm summary assumed scalar book fields; actual unchanged source emits {id,language,start}. TypeError unhashable dict stopped LOBO after all512 full-card scores completed.','scope':'Normalize metadata using book.id for grouping only in this separate adapter. Frozen model/source/key/scorer/threshold/allocation/selection/packets and every score remain unchanged. No new or replacement plants. Same normalization is needed by the cohort audit.','preserved':[R.pin(R.OUT/'run.py'),R.pin(R.GEN/'confirm_packets.jsonl'),R.pin(R.GEN/'confirm_scores.jsonl')],'adapter':R.pin(Path(__file__))})

def confirm_summary():
    R.verify_pins();R.clock('Stage4 existing confirm summary before');ss=R.rows(R.GEN/'confirm_scores.jsonl');ids=R.read('SCREEN.json')['selected_confirm'];cells={};lobos={}
    for id in ids:
        rr=[r for r in ss if r['id']==id];z=R.cell(rr);card=R.C.summarize(rr);card['count_intervals']={k:R.count(v['hits'][0],256) for k,v in card['structure'].items()};card['joint_interval']=R.count(card['joint'][0],256);z['card']=card;z['JOINT']=bool(card['pass'] and z['S2']['inside']);z['reading']='CORNER LEAD' if z['corner']['k']>=13 and z['triple']['k']>=5 and z['JOINT'] else 'NONE' if z['corner']['k']<=5 else 'WEAK'
        refs=R.read('SAVED_REFERENCE.json');z['Fisher_descriptive']={k:{'reference':v['corner'],'two_sided_p':float(R.fisher_exact([[z['corner']['k'],256-z['corner']['k']],[v['corner']['k'],v['corner']['n']-v['corner']['k']]]).pvalue)} for k,v in refs.items() if ('m16'in k or'm20'in k)}
        lo={};base=z['scalars']['b']['inside']
        for book in sorted({bookid(r) for r in rr}):
            a=[r for r in rr if bookid(r)!=book];d=R.dist([r['b'] for r in a],R.EYE_B);lo[str(book)]={'excluded':book,'n':len(a),'b':d,'flip':d['inside']!=base,'corner':R.count(sum(r['b']>=R.CORNER_B and r['S2']<=66 for r in a),len(a))}
        lobos[id]={'full_b_inside':base,'splits':lo,'flips':sum(x['flip'] for x in lo.values())};cells[id]=z
    reading='CORNER LEAD' if any(z['reading']=='CORNER LEAD' for z in cells.values()) else 'NONE' if not R.read('SCREEN.json')['promoted'] or (cells and all(z['reading']=='NONE' for z in cells.values())) else 'WEAK'
    R.save('CONFIRM.json',{'cells':cells,'overall_reading':reading,'n_per_confirm':256,'rule':R.read('PROTOCOL.json')['confirm'],'book_metadata_adapter':'IMPLEMENTATION_CORRECTION.json'});R.save('LOBO.json',lobos);R.clock('Stage4 confirm checkpoint')

def audit():
    R.verify_pins();R.clock('Stage5 independent validation before');rng=random.Random(101290001);physical=[];characters=0
    cps=R.rows(R.GEN/'confirm_packets.jsonl')
    for id in R.read('SCREEN.json')['selected_confirm']:
        chosen=rng.sample([p for p in cps if p['id']==id],16)
        for p in chosen:
            for i in range(9):characters+=R.V.independent_decode(p,i)
            physical.append({'id':id,'trial':p['trial'],'physical_decoder_exact':True})
    samples=rng.sample(cps,32);checks=[];error=0
    for p in samples:
        fresh=R.F.scalar_scores(p['S']);ret=R.F.returns(p['S']);cc=R.V.c6(p['S']);e=max(abs(fresh['b']-p['values']['b']),abs(cc-p['values']['C6']),abs(ret['S2']-p['values']['S2']));error=max(e,error)
        assert ret['S2']==p['values']['S2'] and ret['drop']==p['values']['drop_E1W1'] and ret['opportunities']==1152 and ret['drop_opportunities']==1120
        checks.append({'id':p['id'],'trial':p['trial'],'b_error':fresh['b']-p['values']['b'],'C6_error':cc-p['values']['C6'],'S2_exact':True})
    assert error<1e-9
    cohort={}
    for stage in ['validation','pilot','screen','confirm']:
        ps=[p for p in R.rows(R.GEN/(stage+'_packets.jsonl')) if 'KILL'not in p];group={}
        for id in sorted({p['id'] for p in ps}):
            a=[p for p in ps if p['id']==id];group[id]={'n':len(a),'languages':dict(collections.Counter(p['language'] for p in a)),'books':dict(collections.Counter(bookid(p) for p in a)),'unique_key_hashes':len({p['key_hash'] for p in a}),'guard_repairs':sum(sum(p.get('repairs',[])) for p in a)}
            assert len({bookid(p) for p in a})==9 or stage=='validation';assert len({p['key_hash'] for p in a})==len(a)
        for trial in {p['trial'] for p in ps}:assert len({p['source_hash'] for p in ps if p['trial']==trial})==1
        cohort[stage]=group
    R.verify_pins();R.save('CHECKS.json',{'pass':True,'physical_packets':len(physical),'physical_characters':characters,'physical':physical,'independent_rescore_packets':32,'max_abs_error':error,'rescores':checks,'cohorts':cohort,'all_frozen_pins_unchanged':True,'Eye_reads_or_hashes':0,'recovery_gate_credit':0,'book_metadata_adapter':'IMPLEMENTATION_CORRECTION.json'});R.clock('Stage5 independent validation checkpoint')

if __name__=='__main__':
    if sys.argv[1]=='confirm':seal_correction();confirm_summary()
    elif sys.argv[1]=='audit':audit()
