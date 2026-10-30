import json,subprocess,sys,datetime,hashlib
from fractions import Fraction as F
from pathlib import Path
from phase_driver543 import calculate,NAMES
from menu543 import actions,validate
P=Path(__file__).resolve().parent;G=P/'generated';S=P.parent/'marathon29_rising_onset_20261030/SOURCE_LAWS.json'
def canonical(v):return json.dumps(json.loads(json.dumps(v,sort_keys=True)),sort_keys=True)
def write(p,obj):p.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def stamp(stage):print(datetime.datetime.now(datetime.timezone.utc).isoformat(),stage,flush=True)
def census(n):
 raw=subprocess.check_output([str(G/'census'),str(n)],text=True).splitlines();head=raw[0].split();valid,seen,reps,pairs=map(int,head[2:]); rows={};total=0
 for line in raw[1:]:
  m,c,g,v=map(int,line.split());rows[f'{m},{36*c},{g}']=v;total+=v
 assert canonical(valid)==canonical(seen) and canonical(total)==canonical(n*(n-1)*valid*valid)
 conveyor=sum(v for key,v in rows.items() if int(key.split(',')[2]))
 path_conveyor=sum(v for key,v in rows.items() if (lambda m:m&15==0 and m&240!=0)(int(key.split(',')[0])))
 rising_graph=sum(v for key,v in rows.items() if int(key.split(',')[2]) and (lambda m:(m>>4).bit_count()>(m&15).bit_count())(int(key.split(',')[0])))
 rising=sum(v for key,v in rows.items() if (lambda m:(m>>4).bit_count()>(m&15).bit_count())(int(key.split(',')[0])))
 strict=sum(v for key,v in rows.items() if int(key.split(',')[0])==240)
 costs=[int(key.split(',')[1]) for key in rows if (lambda m:(m>>4).bit_count()>(m&15).bit_count())(int(key.split(',')[0]))]
 return {'N':n,'legal_actions_per_reader_pair':valid,'orbits':reps,'representative_pairs':pairs,'labelled_total':total,'full_graph_conveyor':conveyor,'all0_suffix_conveyor':path_conveyor,'ideal_00001111':strict,'rising_nonconveyor':rising-rising_graph,'rising_full_graph_conveyor':rising_graph,'rising_total':rising,'minimum_rising_S2':min(costs),'mask_S2_counts':rows}
def phases():
 books=json.loads(S.read_text())['books'];data={};summary={}
 for name in NAMES:
  data[name]={}
  for b in books:
   u,r=actions(name,len(b['counts']));validate(u,r);v=calculate(u,r,b['counts'],b['K_histogram'],b['K_total'])
   kh=b['K_histogram'];kt=b['K_total'];components={};recount=[(F(),F()) for _ in range(8)]
   for k in range(1,10):
    mass=kh[k] if k<=8 else kt-sum(kh[1:9])
    if not mass:continue
    h=[0]*10;h[k]=1;isolated=calculate(u,r,b['counts'],h,1);weighted=[(x*F(mass,kt),y*F(mass,kt)) for x,y in isolated]
    components[str(k) if k<9 else '9+']={'mass':str(F(mass,kt)),'unequal':[str(x) for x,y in weighted],'common':[str(y) for x,y in weighted]}
    recount=[(a+x,b+y) for (a,b),(x,y) in zip(recount,weighted)]
   assert canonical([[str(a),str(b)] for a,b in v])==canonical([[str(a),str(b)] for a,b in recount])
   data[name][str(b['book'])]={'language':b['language'],'unequal':[str(x) for x,y in v],'common':[str(y) for x,y in v],'K_histogram':kh,'K_total':kt,'K_contributions':components}
  avg=[]
  for i in range(8):
   vals=[]
   for lang in ('en','fi'):
    rows=[data[name][str(b['book'])] for b in books if b['language']==lang];vals.append((sum((F(z['unequal'][i]) for z in rows),F())/len(rows),sum((F(z['common'][i]) for z in rows),F())/len(rows)))
   avg.append(((vals[0][0]+vals[1][0])/2,(vals[0][1]+vals[1][1])/2))
  ed=sum((a for a,b in avg[:4]),F())/4;es=sum((b for a,b in avg[:4]),F())/4;L=sum((b for a,b in avg[4:]),F())/4;late_d=sum((a for a,b in avg[4:]),F())/4;early=ed+es;late=L+late_d
  assert early>=0 and late_d>=0 and late>=L
  summary[name]={'early':str(early),'late':str(late),'early_unequal':str(ed),'early_common':str(es),'late_common_lower_bound':str(L),'late_unequal':str(late_d),'ratio':str(late/early) if early else None,'ratio_lower_bound':str(L/early) if early else None,'discrepancy':late<L}
  stamp('phase '+name)
 return {'by_book':data,'balanced':summary}
def main():
 mode=sys.argv[1];tree=G/mode;tree.mkdir(parents=True,exist_ok=False)
 stamp(mode+' census start')
 for n in (6,7,8):write(tree/f'census{n}.json',census(n));stamp(mode+' census '+str(n))
 stamp(mode+' phase start');write(tree/'phase.json',phases());stamp(mode+' phase complete')
 if mode=='rebuild':
  for p in sorted(tree.iterdir()):
   a=json.loads(p.read_text());b=json.loads((G/'full'/p.name).read_text());assert canonical(a)==canonical(b),p.name
  stamp('normalized rebuild PASS')
if __name__=='__main__':main()
