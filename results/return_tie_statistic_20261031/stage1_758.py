import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common758 import *
SPECS=[('750main',O/'generated/main/packets.jsonl'),('750screen',O/'generated/screen/packets.jsonl'),('752main',Q/'generated/main/packets.jsonl'),('752placement',Q/'generated/placement/packets.jsonl'),('756strict',M/'generated/menu/packets.jsonl'),('661prose',ROOT/'results/repeat_map_delay_tension_20261030/generated/main/packets.jsonl')]
def classify(p,stage):
 if p.get('control')or p.get('pt')is None:return None
 m=p.get('machine')or p['id']
 if m not in('K0','R_6_3','IRREG_R6_3','FRAME_PRODUCT_c32'):return None
 if stage=='661prose':family='PROSE';dose='natural'
 elif p.get('w')=='R0':family='STRICT_R0'if stage=='756strict'else'R0';dose='R0'
 else:family=p.get('placement','SITES').split('_')[0];dose=str(p.get('w'))
 if stage=='750screen'and not(m=='FRAME_PRODUCT_c32'or family=='PERMUTED'):return None
 return m,family,dose

def main():
 t0=time.monotonic();clock('stage1_before');cells=collections.defaultdict(list);panel=collections.Counter();total=0
 with(G/'saved_rows.jsonl').open('w')as f,(G/'panel_packets.jsonl').open('w')as fp:
  for stage,path in SPECS:
   nt=0
   for p0 in stream(path):
    cc=classify(p0,stage)
    if cc is None:continue
    m,fam,w=cc;p=dict(p0,machine=m);cell=f'{stage}/{m}/{fam}/w{w}'
    z=row(p,cell,fam,stage);ev=events(p['S']);co=components_at_clock(ev)
    z['audit_events']=[[int(co[e['i'],e['j'],e['c']]>=3),int(p['pt'][e['i']][e['c']]==p['pt'][e['j']][e['c']]),int.from_bytes(hashlib.sha256(json.dumps([758000000,e['i'],e['j'],e['c']]).encode()).digest()[:2],'little')%2]for e in ev]
    f.write(json.dumps(z,separators=(',',':'))+'\n');cells[cell].append(z);nt+=1;total+=1
    # Fixed saved panel cap, balanced by language; no count or outcome selection.
    if fam!='SITES'and m!='IRREG_R6_3'and panel[cell,p['language']]<128:
     fp.write(json.dumps(dict(stage=stage,cell=cell,family=fam,packet=p),separators=(',',':'))+'\n');panel[cell,p['language']]+=1
   print(json.dumps(dict(stage=stage,rows=nt,total=total)),flush=True);clock(stage+'_saved_census')
 tab={k:summarize(v)for k,v in sorted(cells.items())};save('CONFOUND_TABLES.json',dict(status='REPORT_ONLY',cells=tab))
 old=load(M/'CLUSTERS.json')['rows'];r0=[r for r in old if r['group']=='R0'];prose=[r for r in old if r['group']=='prose']
 def oldstats(v):
  a=[dict(r,events=r['true_returns']+r['accidental_returns'],t=r['true_returns']/(r['true_returns']+r['accidental_returns']))for r in v];return summarize(a)
 checks=dict(prose=oldstats(prose),R0=oldstats(r0),R0_55plus=[dict(trial=r['trial'],events=r['true_returns']+r['accidental_returns'],share=r['cluster_share'])for r in r0 if r['true_returns']+r['accidental_returns']>=55])
 save('READINGS_1_TO_3.json',checks)
 # The requested cells have no saved relocated w0/w1 draws and only64 strictR0;
 # all therefore have an under128 box. Allocate the maximum256, not adaptively.
 allocation=[dict(machine=m,family=f,w=('R0'if f=='STRICT_R0'else 0 if m=='FRAME_PRODUCT_c32'else 1),n=256,EN=128,FI=128)for m in('FRAME_PRODUCT_c32','K0','R_6_3')for f in('STRICT_R0','BIN','SHIFT')]
 # Matching bands set from saved null count support, before any fresh block.
 # FRAME uses55..95; K0/R6 use40..60 upper-tail as requested.
 save('ALLOCATION.json',dict(cells=allocation,bands={'FRAME_PRODUCT_c32':[55,95],'K0':[40,60],'R_6_3':[40,60]},reason='Every required low-t/high-t target box has fewer128 saved blocks; w0/w1 relocated cells absent. Saved audit sets counts only; no event-count predictor.',saved_panel='First128 EN and128 FI per permitted nonSITES saved cell; all if smaller; no count/outcome selection',panel_counts={str(k):v for k,v in panel.items()},empty_boxes={k:[b for b,z in v['boxes'].items()if z['n']==0]for k,v in tab.items()}))
 checkpoint('stage1',t0,status='PASS',report_only=True,rows=total,cells=len(cells))
if __name__=='__main__':main()
