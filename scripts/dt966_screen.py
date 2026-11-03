"""One east-derived novelty target; synthetic-only power check, no Eye solver."""
from dt966_common import *
import types
import m65_source as SRC
import m65_models as M65
import m65_hist938_models as M60
import m65_hist943_models as M61
import m65_hist945_models as M62
import m65_hist953_models as M63
import m65_hist955_models as GX
import m65_hist956_models as CW
import m65_hist958_models as M64

EAST=[0,2,4,6,8]

def novelty(row,H):return sum(row[t]not in row[:t]for t in range(H))/H

def freeze():
 checkpoint('stage3_before');assert not(D/'DESIGN_TARGET.json').exists()
 # Access only the eastern entries. West tails are neither read nor derived here.
 raw=read(G/'inputs/EYE_PARENT.json')['ciphertext'];east={b:raw[b]for b in EAST};del raw
 cells=read(D/'DEATH_CELLS.json')['rows'];deaths=[c['position']for c in cells if c['kind']=='EYE'and c['body']in EAST and not c['new_completion']]
 H=min(24,int(math.ceil(float(__import__('numpy').percentile(deaths,95))))+1)
 rates={b:novelty(east[b],H)for b in EAST};observed=sum(rates.values())/5;threshold=max(0,observed-1/(5*H))
 doc=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_power_plants=True,anatomy_sha256=sha(D/'ANATOMY_RESULT.json'),derivation_bodies=EAST,west_tails_held_out=True,mechanism='A proposed emitter must sustain the eastern early first-occurrence rate on natural-prose plants. Its hidden dynamics must move repeated source letters onto enough previously unused output labels during the initial legal-depth window.',horizon=H,horizon_rule='min(24,ceil95th percentile EAST historical death position+1); baseline63 only',east_rates=rates,east_mean=observed,threshold=threshold,tolerance='One output label over five eastern horizon windows,1/(5H), below eastern mean; fixed before power check.',packet_pass='Mean fraction of first-occurrence ciphertext labels over EAST bodies firstH outputs >=threshold. Physical output positions, not plaintext units; no decoder or Eye calls.',machine_pass='At least6/8 fresh synthetic packets pass. Failure predicts prior Eye-empty behavior; no retuning after power outcomes.',cohort=dict(plants=8,books=[102,108,111,119,123,128,102,108],source_seed='966320000+100*j+i',key_seed='966330000+100*j+i',order='HISTORICAL_INVENTORY baseline63 order, no new5 completion machines',sources='Inherited map-framed window generator with each encoder own tokenization/rate. All synthetic source books already authenticated in Stage1, natural English prose with artificial seams.'),power_rule='SCREEN_SEPARATES only if >=80% of all runnable receipt-listed baseline machines fail the screen AND deliberately constructed positive control passes. Otherwise SCREEN_UNINFORMATIVE; Stage4 skipped by owner direction.',positive_control='UNSEEN28: reversible A27 rank removal from ordered83face pool, keyed input cyclic shift0..26 and output rotation0..82. Emit reader rank and remove face; reset pool every28emissions excluding previous emitted face. Guarantees no repeated label during first28. This is a screen sensitivity control only; not a Stage4 proposal, no hard-fact or Eye credit.',definition_pins={str(p.relative_to(ROOT)):sha(p)for p in [Path(__file__),ROOT/'scripts/dt966_common.py',ROOT/'scripts/m65_source.py']},scope='The anatomy class is similarly common in nulls. This target is a deliberately tested descriptive design hypothesis, not evidence of an Eye-specific law. A positive control demonstrates only the declared screen property, not all hard facts.')
 write(D/'DESIGN_TARGET.json',doc);checkpoint('stage3_design_freeze_checkpoint',horizon=H,threshold=threshold,east_rates=rates)

def codec_module(modelmodule):
 # Clone pure source definitions in-memory, redirecting physical-unit tokenizer.
 ns=dict(__name__='dt966_source_'+modelmodule.__name__,__file__=str(ROOT/'scripts/m65_source.py'))
 exec(compile((ROOT/'scripts/m65_source.py').read_text(),'m65_source.py','exec'),ns)
 ns.update(tokens=modelmodule.tokens,alphabet=getattr(modelmodule,'alphabet',lambda m:ABC),rate=getattr(modelmodule,'rate',lambda *args:1))
 return types.SimpleNamespace(**ns)

def choose(camp,m,seed):
 rng=random.Random(seed)
 if camp=='M60':return M60.draw_key(m,rng)
 if camp=='M61':return M61.draw_key(m,rng)
 if camp=='M62':return[rng.randrange(27),rng.randrange(27),rng.randrange(83)]
 mod=M65 if camp=='M65'else M64 if camp=='M64'else GX if m in GX.IDS else CW if m in CW.IDS else M63
 return mod.drawkey(m,seed)

def encoder(camp,m):
 return M60 if camp=='M60'else M61 if camp=='M61'else M62 if camp=='M62'else M65 if camp=='M65'else M64 if camp=='M64'else GX if m in GX.IDS else CW if m in CW.IDS else M63

def positive_encode(key,pt):
 shift,q=key;out=[]
 for text in pt:
  pool=list(range(83));previous=None;row=[]
  for t,c in enumerate(text):
   if t and t%28==0:pool=[i for i in range(83)if i!=previous]
   a=(ABC.index(c)+shift)%27;y=pool.pop(a);row.append((y+q)%83);previous=y
  out.append(row)
 return out

def positive_decode(key,ct):
 shift,q=key;out=[]
 for row in ct:
  pool=list(range(83));previous=None;text=''
  for t,y in enumerate(row):
   if t and t%28==0:pool=[i for i in range(83)if i!=previous]
   z=(y-q)%83;a=pool.index(z);assert a<27;pool.pop(a);text+=ABC[(a-shift)%27];previous=z
  out.append(text)
 return out

def power():
 checkpoint('stage3_power_before');t=time.monotonic();spent=used();fr=read(D/'DESIGN_TARGET.json');H=fr['horizon'];threshold=fr['threshold'];models=[r for r in read(D/'HISTORICAL_INVENTORY.json')['rows']if not r.get('new_completion')];books=fr['cohort']['books'];source_cache={};rows=[];pins={};corpus=[]
 for bid in sorted(set(books)):
  for stem in ['text','punct']:corpus.append(dict(book=bid,stem=stem,sha256=sha(G/'books'/f'{stem}{bid}.txt')))
 for j,r in enumerate(models):
  camp,m=r['campaign'],r['model'];mod=encoder(camp,m);pins[mod.__name__]=sha(Path(mod.__file__));srcmod=source_cache.setdefault(mod.__name__,codec_module(mod))if camp not in ['M60','M61','M62']else SRC
  cases=[]
  for i,bid in enumerate(books):
   source_seed=966320000+100*j+i;key_seed=966330000+100*j+i;k=choose(camp,m,key_seed)
   src=srcmod.packet(m if camp not in ['M60','M61','M62']else'MV2',bid,source_seed,k if camp not in ['M60','M61','M62']else None);pt=src['plaintext'];inp=[[ABC.index(c)for c in s]for s in pt]if camp in ['M60','M61','M62']else pt
   ct=mod.encode(m,k,inp)
   assert all(len(ct[b])>=H for b in EAST)
   if i==0:
    dec=M60.inverse(m,k,ct)if camp=='M60'else M61.inverse(m,k,ct)if camp=='M61'else mod.decode(m,k,ct)
    assert dec==inp,('SYNTHETIC_ROUNDTRIP_FAIL',camp,m)
   rates=[novelty(ct[b],H)for b in EAST];value=sum(rates)/5;passed=value+1e-14>=threshold
   name=f'{camp}_{m}_{i}';write(DG/'plants'/f'{name}.json',dict(model=m,campaign=camp,key=k,source=src,ciphertext=ct))
   cases.append(dict(case=i,book=bid,source_seed=source_seed,key_seed=key_seed,score=value,passes=passed,body_rates=rates,ciphertext_sha256=digest(ct),input_sha256=sha(DG/'plants'/f'{name}.json')))
  count=sum(c['passes']for c in cases);rows.append(dict(machine=camp+'_'+m,campaign=camp,model=m,plant_passes=count,screen_pass=count>=6,predicts_eye_failure=count<6,cases=cases,known_key_roundtrip=True));write(D/'POWER_PROGRESS.json',dict(rows=rows));checkpoint('screen_machine_checkpoint',machine=camp+'_'+m,plant_passes=count)
 pos=[]
 for i,bid in enumerate(books):
  src=SRC.packet('MV2',bid,966340000+i);rng=random.Random(966350000+i);key=[rng.randrange(27),rng.randrange(83)];ct=positive_encode(key,src['plaintext']);assert positive_decode(key,ct)==src['plaintext'];assert all(a!=b for row in ct for a,b in zip(row,row[1:]));score=sum(novelty(ct[b],H)for b in EAST)/5;pos.append(dict(case=i,score=score,passes=score>=threshold,source_seed=966340000+i,key=key,roundtrip=True))
 positive_pass=sum(p['passes']for p in pos)>=6;fails=sum(r['predicts_eye_failure']for r in rows);separates=fails>=math.ceil(.8*len(rows))and positive_pass
 result=dict(label='SCREEN_SEPARATES'if separates else'SCREEN_UNINFORMATIVE',runnable_machines=len(rows),listed_baseline_machines=len(models),prompt_baseline=61,predicts_failure=fails,rejection_fraction=fails/len(rows),required_failures=math.ceil(.8*len(rows)),positive_control_passes=sum(p['passes']for p in pos),positive_control_total=8,positive_control=pos,rows=rows,encoder_pins=pins,corpus_pins=corpus,no_eye_solver_or_west_tail_target_access=True,definition_sha256=sha(D/'DESIGN_TARGET.json'),stage4_authorized=separates,conditional_corpus_scope=True)
 write(D/'SCREEN_RESULT.json',result)
 if not separates:write(D/'STAGE4_NOT_RUN.json',dict(label='NOT_REACHED_SCREEN_UNINFORMATIVE',reason='Owner requires >=80% prior-empty machine rejection plus passing positive control before Stage4. Frozen target fails sensitivity/specificity power check; no replacement threshold, proposals, gates or Eye runs.',rejected=fails,runnable=len(rows),positive=sum(p['passes']for p in pos)))
 charge('stage3_power',max(0,time.monotonic()-t-(used()-spent)));checkpoint('stage3_checkpoint',label=result['label'],rejected=fails,runnable=len(rows),positive=sum(p['passes']for p in pos));assert time.monotonic()-t<1800

if __name__=='__main__':globals()[sys.argv[1]]()
