from base778 import *
import independent778 as I
def giants():
 clock('late_giant_certificate_before');out=collections.defaultdict(list)
 for slot in range(2):
  for stage in ['main','report']:
   for q in rows(P775/'generated'/stage/f'part{slot}'/'packets.jsonl'):
    if q['id']not in ['R63_BX','R63_W1_BX','R63_W2','K0_W1','K0_F1']or q['ordinal']>=256:continue
    wins=I.merged((i,j,d,s,e)for i,j,d,s,e,_ in I.discover(q['S']));large=set(max(I.components(wins),key=len,default=[]));carry=False;clocks=[]
    for a in wins:
     if a[:3]!=(7,8,-1):continue
     for b in wins:
      if b[:3]!=(7,8,-2):continue
      for t in range(max(a[3],b[3]),min(a[4],b[4])):
       if {OFF[7]+t,OFF[8]+t-1,OFF[8]+t-2}<=large:carry=True;clocks.append(t)
    deletions={}
    for offset in [-1,-2]:
     gs=I.components([w for w in wins if w[:3]!=(7,8,offset)]);pieces=[len(set(g)&large)for g in gs];deletions[str(offset)]=max(pieces,default=1)
    out[q['id']].append(dict(trial=q['trial'],largest=len(large),overlap_carries=carry,overlap_clocks=sorted(set(clocks)),largest_remaining_original_piece=deletions))
 summary={}
 for a,v in out.items():
  assert len(v)==256;big=[r for r in v if r['largest']>5];summary[a]=dict(n=256,giants=len(big),exact_overlap_carries=sum(r['overlap_carries']for r in big),deleting_minus1_breaks_giant_to_le5=sum(r['largest_remaining_original_piece']['-1']<=5 for r in big),deleting_minus2_breaks_giant_to_le5=sum(r['largest_remaining_original_piece']['-2']<=5 for r in big))
 save('GIANT_OVERLAP_CERTIFICATE.json',dict(classification='LATE_DESCRIPTIVE',weight=0,definition='A simultaneous pair of -1/-2 edges at the same W4 clock, with all three endpoints in the original largest class. Deletion re-traverses the graph and measures the largest surviving part of that original class.',summary=summary,blocks=dict(out)))
 checkpoint('late_giant_certificate',summary=summary);return dict(summary=summary)
def old766():
 clock('late_766_before');count=n=0;total=0
 for q in rows(ROOT/'results/clean_class_corner_20261031/generated/main/packets.jsonl'):
  if q['id']!='R_6_3_W1':continue
  r=I.measure(q['S']);n+=1
  floor=r['M']>=12 and r['closures_m']>=7 and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
  cm=floor and r['doubles']==0 and 45<=r['S2']<=95 and r['bins'][0]<=6 and r['bins'][1]>=8 and 327<=r['R']<=399 and 100<=r['J']<=122 and r['largest']<=5;count+=cm
 save('766_W1_RECOUNT.json',dict(classification='LATE_DESCRIPTIVE',weight=0,n=n,CMm5=count,stated=dict(n=2048,CMm5=8),agrees=n==2048 and count==8,independent_detector=True))
 checkpoint('late_766',n=n,CMm5=count);return dict(n=n,CMm5=count)
def power_rebuild():
 from power778 import run
 before=read(D/'POWER.json');h=sha(D/'CONTROL_LEDGER.json');run(n=read(D/'MAIN_ALLOCATION.json')['n']);after=read(D/'POWER.json');assert canon(before)==canon(after);assert h==sha(D/'CONTROL_LEDGER.json')
 save('POWER_REBUILD.json',dict(all_equal=True,full20000replicates_each_rate=True,exhaustive_boundaries=True,hash=digest(after),control_ledger_unchanged=True));return dict(all_equal=True)
def saved_bundle():
 for p in D.glob('*.py'):compile(p.read_bytes(),str(p),'exec')
 import owner778
 a=owner778.run();b=giants();c=old766();d=power_rebuild()
 return dict(owner=a,giants=b,old766=c,power=d)
def additional_saved():
 clock('late_additional_saved_before');rr=[r for slot in range(2)for stage in ['main','report']for r in rows(P775/'generated'/stage/f'part{slot}'/'rows.jsonl')];by={(r['trial'],r['id']):r for r in rr}
 old={(r['trial'],r['id'])for slot in range(2)for r in rows(G/f'rebuild{slot}.jsonl')};selected=set()
 for a in ['R63_BX','R63_W1_BX','K0_W1','K0_F1','R63_BX_NULL']:
  pool=[r for r in rr if r['id']==a and not r['CMm5']and(r['trial'],r['id'])not in old];chosen=sorted(pool,key=lambda r:digest([778000128,a,r['trial']]))[:128];assert len(chosen)==128;selected.update((r['trial'],r['id'])for r in chosen)
 out=[];diff=[]
 for slot in range(2):
  for stage in ['main','report']:
   for q in rows(P775/'generated'/stage/f'part{slot}'/'packets.jsonl'):
    k=q['trial'],q['id']
    if k not in selected:continue
    z=I.measure(q['S']);r=by[k]
    for f in ['S2','lag','bins','R','J','M','merged_windows','closures_m','triangle_agreements','triangle_failures','noncommuting','largest','n5','component_sizes','doubles','passages','extras']:
     if z[f]!=r[f]:diff.append(dict(trial=k[0],id=k[1],field=f,ours=z[f],saved=r[f]))
    out.append(dict(trial=k[0],id=k[1],hash=digest({f:z[f]for f in z if f not in ['windows','merged']})))
 assert len(out)==640;save('ADDITIONAL_SAVED_CONTROLS.json',dict(classification='LATE_DESCRIPTIVE',weight=0,n=len(out),per_cell=128,discrepancies=diff,selection='Fixed SHA256 [778000128,id,trial], excluding all prior audited blocks and every CMm5-positive block.',packets=out,null_scope='775 has no W1BX own-null cell; its existing BX own-null is used here. Every fresh W1BX own-null replays its own parent-bound channel in full validation.'))
 checkpoint('late_additional_saved',n=len(out),differences=len(diff));return dict(n=len(out),differences=len(diff))
