"""RETWIDTH1264 frozen single-metric confirmatory puzzle return experiment."""
from rw1264_common import *
import argparse

def prepare():
 clock('stage0_protocol_before');books=fresh_sources()
 old=read(G/'frozen/PROTOCOL1263.json')
 # Verify the exact historical scientific definitions, not execution bookkeeping.
 for f in old['frozen_files']:
  p=G/'frozen'/Path(f['path']).name
  if p.exists():assert pin(p)['sha256']==f['sha256'],p
 protocol=dict(start_utc=START.isoformat(),deadline_utc=(START+dt.timedelta(seconds=9000)).isoformat(),base_git=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
  primary='S3 whole-interval deduplicated G4, Eye value13; exact1263 graph rule including openings. Actual return vertices only; inverse maps and graph transitive closure; no absent vertex bridging, endpoint-only or singleton background-mask ties.',
  observed_primary=13,secondary='Descriptive only: S3-dd G2/G3; G4 with openings and closure-compatible backbone IDs0..8,13,16,17; G4 with openings and U29. All use the same S3-projected controls; change counting maps only, not source projection.',
  laws=KINDS,laws_description='Exact1262 key function: L1249 uniform even-defect<=2 endpoints, T0 identity; W(s) exact uniform support-s subset and uniform derangement, T0 identity; C0nd uniform full pulls. All729 reader-pair zero-double conditioning per row; N83/A27/readers3a; pre-move emission, same reset deck for nine bodies.',
  books=books,source='Exact1248 accent-fold A27 contiguous random windows per body, matching1248 opening/fork conditioning; then1263 simultaneous S3+opening equality closure with lexicographically earliest source cell. No selection on ciphertext, readability or return count; no extra nonopening-mask projection. Both books equally weighted per language.',
  correctness='Reproduce Eye S3 G2/G3/G4=5/5/13 and U G4=12. Replay256 main-phase1263 seeds for L1249 and C0nd EN PG1400, compare count-by-count and central95 to1263 retained controls (if unavailable compare exact frozen1263 implementation). Ten known-key packets per law per fresh book: decode, independent card replay, all18 window relabelings, independent occurrence-pair/BFS counter; optimized projection equals1263. Stop on any mismatch.',
  pilot=dict(packets_per_law_per_book=256,all_laws=True,training='First128 per book; pool two books within language for256 training values/law. W4 lower than C0nd; single integer threshold minimizes balanced training errors; tie smallest threshold.',holdout='Last128 per book; pooled256 untouched values/law/language. Correct>=80% (205/256) for each of W4/C0nd in EACH language, interpreting8/10 as80%. No threshold adjustment after holdout. If fail, stop before main; no Eye-law decision.'),
  main=dict(packets_per_law_per_book=4096,packets_per_language_per_law=8192,total_packets=114688,seed_phase='main independent of correctness/pilot',central95='inverted_cdf order-statistic2.5/97.5 percentiles',p='one-sided upper (1+number controls>=13)/(n+1), ties extreme',correction=14,decision='Reject law iff Bonferroni14 corrected p<0.01 in BOTH EN and FI; report per-language placement. Smallest tested W(s) not rejected is descriptive, not inferred universal monotonic width boundary. L1249 separately tested. No posthoc extra samples or tests.'),
  seed_rule='1264000000000+phase*10^9+FI*10^8+book_index*10^6+index; check0,pilot1,main2. Key seed adds10^7*(1+index in [L1249,W4,W6,W8,W12,W16,C0nd]). Source draws paired across laws; independent keys.1263 reference uses its original main phase seeds/law index.',
  limitations='Candidate S3 windows were selected on eyes and are not proven literal copies;1251 disproves all literal simultaneously. Controls project same coordinates, not full selected Eye equality patterns. Source/key-prior rejection, not hard family exclusion; no inference on untested priors or widths. Fresh books do not make selected copy coordinates fresh.',
  pinned_files=[pin(p) for p in sorted((G/'frozen').iterdir())],script_pins=[pin(ROOT/'scripts'/n) for n in ('rw1264_common.py','rw1264_sources.py','rw1264_run.py')],public_inputs=[pin(ROOT/'data/derived/messages.json')],
  workers=1,maximum_threads=1,stage0_free_gib=shutil.disk_usage(ROOT).free/2**30,eye_key_fits=0,eye_decoders=0,recovery_gate_credit=0)
 assert not (R/'PROTOCOL.json').exists(),'PROTOCOL_ALREADY_FROZEN'
 dump('PROTOCOL',protocol);clock('stage0_protocol_checkpoint',protocol=pin(R/'PROTOCOL.json'))

def check():
 clock('stage1_before');assert (R/'PROTOCOL.json').exists()
 ct=eye();public=count(ct);assert public==independent(ct)
 assert public['S3']==[5,5,13] and public['U'][2]==12
 # Historical replay definitions loaded into an isolated namespace; no runtime import.
 old=dict(globals());old['KINDS']=['C0nd','L1249','W4','W8','W16'];old['CORPORA']={}
 old['SOURCES']={'en':'results/near_class_replication_20261025/generated/sources/pg1400.txt','fi':'results/near_class_replication_20261025/generated/sources/pg11940.txt'}
 nodes=[n for n in ast.parse((G/'frozen/rc1263_common.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name in ('corpus','source','packet','project','count','independent')]
 # corpus/source originally live in1248; load those explicitly.
 defs('rs1248_common.py',['corpus','source'],old)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),'frozen1263','exec'),old)
 refs=[]
 for kind in ('L1249','C0nd'):
  values=[];historical_path=ROOT/f'generated/rc1263/main_en_{kind}.json'
  retained=read(historical_path)[:256] if historical_path.exists() else None
  for i in range(256):
   c,meta,pt,q,U,ct=old['packet'](kind,'en',i,'main')
   assert c==old['independent'](ct)
   current=count(ct);assert all(current[tag]==v for tag,v in c.items())
   if retained is not None:
    assert retained[i]['counts']==c and retained[i]['seed']==meta['seed']
   values.append(c['S3'][2])
  refs.append(dict(kind=kind,lang='en',n=256,central95=range95(values),min=min(values),max=max(values),retained_count_by_count_match=retained is not None,seeds='original1263 main indices0..255'))
 rows=[]
 for book in fresh_sources():
  use_book(book)
  for kind in KINDS:
   for i in range(10):
    c,meta,pt,q,U,ct=fresh_packet(kind,book,i,'check')
    assert decode(ct,U,q)==pt
    assert ct==encode_returns(pt,inverse(q),U)==physical_returns(pt,inverse(q),U)
    if kind!='C0nd':assert physical(pt,[[(x-1)%N for x in u] for u in U],q)==ct
    before,_=source(book['language'],meta['seed']);assert projected(before)==project(before)
    for w in WINDOWS['S3']:
     assert isomorph(ct[w['i']][w['s']:w['s']+w['n']],ct[w['j']][w['t']:w['t']+w['n']])
    assert c==independent(ct)
    rows.append(dict(book=book['id'],kind=kind,index=i,counts=c,seed=meta['seed']))
  clock('stage1_book_checkpoint',book=book['id'],packets=70)
 write(G/'correctness.json',rows)
 dump('CORRECTNESS',dict(all_passed=True,public=public,historical256=refs,fresh_packets=len(rows),physical_characters=sum(L)*len(rows),window_checks=18*len(rows),independent_counters=True,optimized_projection_exact=True,bulk=pin(G/'correctness.json')))
 clock('stage1_checkpoint',fresh_packets=len(rows),reference_packets=512)

def generate(phase,n):
 rows_summary=[]
 for book in fresh_sources():
  use_book(book)
  for kind in KINDS:
   clock(phase+'_cell_before',book=book['id'],kind=kind)
   rows=[];t0=time.monotonic()
   for i in range(n):
    c,meta,pt,q,U,ct=fresh_packet(kind,book,i,phase)
    assert c==independent(ct)
    rows.append(dict(index=i,counts=c,**meta))
    if (i+1)%256==0:clock(phase+'_progress',book=book['id'],kind=kind,packets=i+1,cell_seconds=round(time.monotonic()-t0,3))
   path=G/f'{phase}_{book["language"]}{book["book_index"]}_{kind}.json';write(path,rows)
   rows_summary.append(dict(book=book['id'],lang=book['language'],book_index=book['book_index'],kind=kind,n=n,bulk=pin(path)))
   dump(phase.upper()+'_CELLS',dict(cells=rows_summary,complete=len(rows_summary)==28))
   clock(phase+'_cell_checkpoint',book=book['id'],kind=kind,n=n)
 return rows_summary

def load_cell(cell):return read(ROOT/cell['bulk']['path'])
def pilot():
 clock('stage2_before');assert read(R/'CORRECTNESS.json')['all_passed']
 cells=generate('pilot',256);power=[]
 for lang in ('en','fi'):
  vals={k:[load_cell(c) for c in cells if c['kind']==k and c['lang']==lang] for k in ('W4','C0nd')}
  train={k:[r['counts']['S3'][2] for rows in vv for r in rows[:128]] for k,vv in vals.items()}
  test={k:[r['counts']['S3'][2] for rows in vv for r in rows[128:]] for k,vv in vals.items()}
  errors=lambda t:sum(x>t for x in train['W4'])+sum(x<=t for x in train['C0nd'])
  t=min(range(-1,max(train['W4']+train['C0nd'])+1),key=lambda t:(errors(t),t))
  correct={'W4':sum(x<=t for x in test['W4']),'C0nd':sum(x>t for x in test['C0nd'])}
  perbook={k:[sum((r['counts']['S3'][2]<=t) if k=='W4' else (r['counts']['S3'][2]>t) for r in rows[128:]) for rows in vals[k]] for k in vals}
  power.append(dict(lang=lang,threshold=t,training_errors=errors(t),correct=correct,out_of_each=256,per_book_correct_out_of128=perbook,passes=min(correct.values())>=205))
 passed=all(p['passes'] for p in power)
 dump('PILOT',dict(packets=7168,power=power,passed=passed,main_authorized=passed,correction_floor_main=14/8193))
 clock('stage2_checkpoint',passed=passed,power=power)

def main():
 clock('stage3_before');assert read(R/'PILOT.json')['passed'],'PILOT_FAILED_STOP'
 cells=generate('main',4096);public=read(R/'CORRECTNESS.json')['public'];places=[]
 for lang in ('en','fi'):
  for kind in KINDS:
   selected=[c for c in cells if c['lang']==lang and c['kind']==kind];assert len(selected)==2
   data=[r for c in selected for r in load_cell(c)]
   primary=placement([r['counts']['S3'][2] for r in data],13)
   secondary={f'{tag}_G{k}':placement([r['counts'][tag][ix] for r in data],public[tag][ix]) for tag,ix,k in [('S3',0,2),('S3',1,3),('backbone',2,4),('U',2,4)]}
   places.append(dict(lang=lang,kind=kind,primary=primary,perbook=[dict(book=c['book'],**placement([r['counts']['S3'][2] for r in load_cell(c)],13)) for c in selected],secondary_descriptive=secondary))
 verdicts={k:all(c['primary']['p_bonferroni14']<.01 for c in places if c['kind']==k) for k in KINDS}
 smallest=next((s for s in (4,6,8,12,16) if not verdicts[f'W{s}']),None)
 dump('MAIN',dict(packets=114688,cells=places,rejected_both_languages=verdicts,smallest_tested_width_not_rejected=smallest,range_type='central95 inverted_cdf',p_floor=14/8193,source_key_prior_only=True))
 clock('stage3_checkpoint',verdicts=verdicts,smallest_tested_width_not_rejected=smallest)

def replay():
 clock('replay_before');stage='main' if (R/'MAIN.json').exists() else 'pilot';cells=read(R/(stage.upper()+'_CELLS.json'))['cells'];rows=[]
 for c in cells:
  book=next(b for b in fresh_sources() if b['id']==c['book']);use_book(book);data=load_cell(c)
  assert pin(ROOT/c['bulk']['path'])==c['bulk']
  for i in (0,len(data)//2,len(data)-1):
   counts,meta,pt,q,U,ct=fresh_packet(c['kind'],book,i,stage)
   assert data[i]==dict(index=i,counts=counts,**meta)
   assert decode(ct,U,q)==pt and physical_returns(pt,inverse(q),U)==ct
   assert counts==independent(ct)
   rows.append(dict(book=c['book'],kind=c['kind'],index=i))
 if stage=='main':
  for c in read(R/'MAIN.json')['cells']:
   h=collections.Counter(r['counts']['S3'][2] for b in cells if b['lang']==c['lang'] and b['kind']==c['kind'] for r in load_cell(b))
   assert 14*(1+sum(n for x,n in h.items() if x>=13))/(1+sum(h.values()))==c['primary']['p_bonferroni14'] or c['primary']['p_bonferroni14']==1
 dump('REPLAY',dict(all_passed=True,stage=stage,packets=len(rows),physical_characters=len(rows)*sum(L),independent_p_values=stage=='main',rows=rows))
 clock('replay_checkpoint',packets=len(rows))

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['prepare','check','pilot','main','replay']);stage=parser.parse_args().stage
 try:globals()[stage]()
 except Exception as e:
  dump('FAILURE',dict(stage=stage,error_type=type(e).__name__,message=str(e),utc=dt.datetime.now(dt.timezone.utc).isoformat()));raise
