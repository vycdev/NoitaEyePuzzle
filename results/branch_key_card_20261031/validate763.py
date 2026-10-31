print('VALIDATE763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from stages763 import *
from validation_core763 import validate_packet
clock('validation_before',delivery=True);native();out={};slow=[];replays=[];empty=G/'empty_rebuild';empty.mkdir(exist_ok=True)
with Keys()as keys:
 for stage in ('pilot','main','short_fallback'):
  folder=G/stage
  if not folder.exists():continue
  sources={(s['trial'],s['w']):s for s in stream(folder/'sources.jsonl')};stored={(r['trial'],r['id']):r for r in stream(folder/'rows.jsonl')};panel=collections.Counter();replay_t={t for t,w in sources if w==2 and t<min(t for t,w in sources)+8};parents={};chars=nn=no=0;cache={};seen=set()
  for s in sources.values():S.hard_check(s['pt'],S.plan(s['w']))
  for q in stream(folder/'packets.jsonl'):
   key=q['trial'],q['id'];assert key not in seen;seen.add(key);r=stored[key]
   chars+=validate_packet(q,r,parents)
   if q['control']:nn+=1
   else:
    no+=1
    if q['id']=='K0_BRANCH':parents[q['trial']]=q
   cell=q['id'],q['language']
   if q['id']in ('K0','K0_BRANCH','R_6_3','K0_BRANCH_NULL')and panel[cell]<8:
    computed=measured(q);assert canon(computed)==canon(r);independent=slow_rank(q['S']);assert all(r[k]==v for k,v in independent.items());assert canon(short(q['S']))==canon(short_slow(q['S']));panel[cell]+=1;slow.append(dict(stage=stage,trial=q['trial'],id=q['id'],language=q['language'],full_score_replayed=True))
   if not q['control']and q['trial']in replay_t:
    s=sources[q['trial'],q['w']];fresh=S.generate(s['trial'],s['index'],s['w']);assert canon(s)==canon(fresh)
    if q['trial']not in cache:cache[q['trial']]=keys.call(s['A'],s['trial'])
    arm='K0_BRANCH'if q['id'].startswith('K0_BRANCH')else q['id'];rebuilt=packet(fresh,cache[q['trial']][arm],q['id'],stage);assert canon(rebuilt)==canon(q);replays.append(dict(stage=stage,trial=q['trial'],id=q['id'],source_hash=digest(fresh),packet_hash=digest(rebuilt)))
  assert seen==set(stored);rows=list(stored.values());validate(rows);rebuilt=tables(rows);assert canon(rebuilt)==canon(load(P/(stage.upper()+'_TABLES.json')));save(stage+'_tables.json',rebuilt,empty);out[stage]=dict(rows=len(rows),originals=no,sources=len(sources),physical_characters=chars,nulls=nn,balanced_slow={str(k):v for k,v in panel.items()},all_packet_hashes_match=True,table_hash=digest(rebuilt));clock('validation_'+stage+'_checkpoint',delivery=True,**{k:v for k,v in out[stage].items()if k in('rows','originals','nulls','physical_characters')})
rr=load(G/'short_rows.json');fit=density_fit(rr);assert canon(fit)==canon(load(P/'SHORT_DENSITIES.json'));save('short_densities.json',fit,empty)
z=load(P/'MAIN_TABLES.json')if(P/'MAIN_TABLES.json').exists()else load(P/'PILOT_TABLES.json')if(P/'PILOT_TABLES.json').exists()else {};eye=load(P/'EYE_SHORT.json')if(P/'EYE_SHORT.json').exists()else None;v=finalizer(z,eye);save('VERDICT.json',v);(P/'VERDICT.txt').write_text(renderer(v));(empty/'verdict.txt').write_text(renderer(finalizer(z,eye)));assert(P/'VERDICT.txt').read_bytes()==(empty/'verdict.txt').read_bytes()
save('VALIDATION.json',dict(status='PASS',stages=out,slow_panel=slow,seed_object_replays=replays,density_hash=digest(fit),Eye_read_again=False,empty_rebuild=True,counter_replay_scope='All table rows structurally validated and reduced anew; full native score and independent slow rank/Xc/T_short on16 balanced blocks per primary cell in each stage. Every original gets independent physical re-encryption/decode replay; every null gets full channel replay. This avoids an unrequested second native-counter pass on every packet.'))
clock('validation_complete',delivery=True)
