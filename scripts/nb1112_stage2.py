"""Sealed exposed-development power pilot; no Eye packet imports or reads."""
from nb1112_sources import *
from nb1112_readability import features,independent_features
def seal():
 clock('stage2_seal_before');pushed(R/'NAMEBEAM1112.json');assert read(R/'CONTROLS1112.json')['status']=='PASS';source_plan();prepare_nulls();rows=[];books=[]
 families=read(R/'PINS1112.json')['pilot_families'];members=read(ROOT/'results/multicard_1109_20261106/MEMBERS1109.json')
 # Member choice is a seed-only draw; never depends on a decoder outcome.
 for case,book in enumerate(PILOT_BOOKS):
  books.append(fetch(book));family=families[case//2];mm=[m for m in members if m['family']==family];seed=1112200000+case;m=random.Random(seed).choice(mm);x=natural(m,seed,book)
  inp=G/f'inputs/pilot{case}.json';ans=G/f'answers/pilot{case}.json';write(inp,dict(ciphertext=x['ciphertext']));write(ans,x)
  nullseed=1112250000+case;child,cert=make_null(None,x['ciphertext'],nullseed,truth=None)
  np=G/f'inputs/null{case}.json';cp=G/f'null{case}_certificate.json';write(np,dict(ciphertext=child));write(cp,cert)
  rows.append(dict(case=case,family=family,member=m['name'],seed=seed,book=book,input=pin(inp),answer=pin(ans),null_seed=nullseed,null=pin(np),null_certificate=pin(cp),null_changes=cert['changes']))
  print('sealed synthetic parent',case,family,m['key'],'nullchanges',cert['changes'],flush=True)
 write(R/'SOURCES1112.json',dict(books=books,used_ids=PILOT_BOOKS,gate_ids_reserved_unread=GATE_BOOKS,disjoint_from_selector_and_readability_training=True))
 write(R/'PILOT_INPUT_SEAL1112.json',dict(status='SEALED_BEFORE_DECODER_CALLS',rows=rows,source_plan=pin(R/'SOURCE_PLAN1112.json'),namebeam=pin(R/'NAMEBEAM1112.json'),widths=[256,4096,65536],plants=4,nulls=4,plants_exposed=True,plant_member_policy='Exposed true member only, optimistic power/survival measurement. Fresh gate, if authorized, will hide and search all122members.',null_member_policy='Each null searched over every retained member in its family at each width; highest SELECTOR1076 full score is graded.',null_draw_policy='One fixed seed per parent; only frozen strict-null construction rejection criteria. No resampling on decoder results.',Eye_reads=0))
 clock('stage2_sealed');checkpoint('stage2 seal four fresh prose plants and four strict nulls before calls')
def run():
 clock('stage2_pilot_before');pushed(R/'PILOT_INPUT_SEAL1112.json');f=read(R/'NAMEBEAM1112.json')
 for q in f['implementation']+[f['native'],f['selector_table']]:assert pin(q['path'])==q
 seal=read(R/'PILOT_INPUT_SEAL1112.json');members=read(ROOT/'results/multicard_1109_20261106/MEMBERS1109.json');rows=[];summary=[]
 for width in seal['widths']:
  clock('stage2_width_before',width=width);ww=[];nullrows=[]
  # Wide calls bounded by price forecast and the 1h45m stage deadline.
  if width==65536 and summary:
   estimate=max(r['seconds']for r in rows if r['kind']=='plant'and r['width']==4096)*16
   if estimate*4>(6300-clock('stage2_wide_price_check'))-120:
    summary.append(dict(width=width,status='PRICE_BLOCKED_WITHIN_STAGE_TIME',estimated_seconds_per_member=estimate));break
  for c in seal['rows']:
   assert pin(c['input']['path'])==c['input']and pin(c['answer']['path'])==c['answer'];x=read(ROOT/c['answer']['path']);m=x['model'];packet=read(ROOT/c['input']['path'])['ciphertext']
   label=f'pilot{c["case"]}_w{width}';out=beam(m,packet,width,label,truth=inverse(x['naming']),timeout=min(600,max(1,int(6200-clock('stage2_plant_before',width=width,case=c['case'])))))
   best=out['top'][0]if out['top']else None;correct=sum(a==b for a,b in zip(sum(best['plaintext'],[]),sum(x['plaintext'],[])))if best else 0
   card=features(best['plaintext'])if best else None;truecard=features(x['plaintext']);ind=independent_features(best['plaintext'])if best else None
   if card:assert all(abs(card[k]-ind[k])<1e-7 for k in card)
   tr=[json.loads(line)for line in(ROOT/out['trace']['path']).read_text().splitlines()];drop=next((r for r in tr if not r['true_alive']),None)
   depths=[r for r in tr if r['new_glyph']]
   row=dict(kind='plant',width=width,case=c['case'],family=c['family'],member=c['member'],seconds=out['seconds'],status=out['status'],correct=correct,total=sum(L),fraction=correct/sum(L),exact=correct==sum(L),certified_equivalent=best is not None,gate_accuracy_pass=correct>=math.ceil(.98*sum(L))and best is not None,readability=card,planted_readability=truecard,drop=drop,depths=depths,output=out['output'],trace=out['trace'],expansions=out['expansions'])
   rows.append(row);ww.append(row);write(G/'pilot_progress.json',rows);print(json.dumps({k:row[k]for k in ['kind','width','case','seconds','status','correct']}),flush=True)
  for c in seal['rows']:
   packet=read(ROOT/c['null']['path'])['ciphertext'];calls=[];best=None
   for m in [m for m in members if m['family']==c['family']]:
    out=beam(m,packet,width,f'null{c["case"]}_{m["name"]}_w{width}',timeout=min(600,max(1,int(6250-clock('stage2_null_member_before',width=width,case=c['case'],member=m['name'])))))
    calls.append(dict(member=m['name'],seconds=out['seconds'],status=out['status'],output=out['output'],expansions=out['expansions']))
    if out['top']:
     r=out['top'][0];tie=(-r['score'],r['plaintext'],r['inverse_naming'],m['name'])
     if best is None or tie<best[0]:best=(tie,r,m)
   card=features(best[1]['plaintext'])if best else None
   row=dict(kind='null',width=width,case=c['case'],family=c['family'],member_calls=len(calls),calls=calls,best_member=best[2]['name']if best else None,best_score=best[1]['score']if best else None,readability=card,readable=bool(card and card['accepted_v3']),seconds=sum(r['seconds']for r in calls))
   rows.append(row);nullrows.append(row);write(G/'pilot_progress.json',rows)
  seconds=max([r['seconds']for r in ww]+[q['seconds']for r in nullrows for q in r['calls']]);forecast=122*seconds/2
  passed=sum(r['gate_accuracy_pass']for r in ww)>=3 and not any(r['readable']for r in nullrows)and forecast<=2700
  summary.append(dict(width=width,plants_recovered=sum(r['gate_accuracy_pass']for r in ww),exact=sum(r['exact']for r in ww),true_naming_survives=sum(r['drop']is None for r in ww),nulls_readable=sum(r['readable']for r in nullrows),forecast_122_members_2_workers_seconds=forecast,forecast_basis='Conservative maximum completed member call x122/2; startup/table I/O included. Finite estimate, not worst-case bound.',PILOT_PASS=passed,plant_seconds=[r['seconds']for r in ww]))
  write(G/'pilot_summary_progress.json',summary)
 status='PILOT_PASS'if any(r.get('PILOT_PASS')for r in summary)else'NAMEBEAM_WALL'
 write(G/'pilot_all_rows.json',rows)
 write(R/'PILOT1112.json',dict(status=status,summary=summary,plants=[{k:v for k,v in r.items()if k!='depths'}for r in rows if r['kind']=='plant'],nulls=[r for r in rows if r['kind']=='null'],detail=pin(G/'pilot_all_rows.json'),full_per_depth_telemetry='Every processed occurrence and every first-appearance depth retained in each pinned trace, including body/clock/glyph, pool rank, truth/best/cutoff scores.',Eye_reads=0))
 clock('stage2_complete',status=status);checkpoint('stage2 '+status+' width pilot and strict-null language results')
if __name__=='__main__':seal()if sys.argv[-1]=='seal'else run()
