import json,pathlib,random,hashlib,datetime,time
import rebuild892 as r
P=pathlib.Path(__file__).resolve().parent

def plant(spec):
 texts=[''.join(chr(0x1000+100*b+i) for i in range(25)) for b in range(9)];ch=0x2000
 for length,bodies in spec:
  s=''.join(chr(ch+i) for i in range(length));ch+=length
  for b in bodies:
   texts[b]+=chr(ch)+s;ch+=1
 return texts

def run():
 cases=[
 ('M12_base',[(28,[0,1,2])]*4,{'M':12,'R':336,'J':112,'largest':3,'unused':6,'confined':True},True),
 ('R327',[(27,[0,1,2])]*3+[(28,[0,1,2])],{'M':12,'R':327,'J':109},True),
 ('R399',[(26,[0,1,2]),(27,[0,1,2]),(30,[4,6,7,8]),(30,[4,6,7,8])],{'M':18,'R':399,'J':113,'unused':2},True),
 ('J100',[(25,[0,1,2])]*2+[(25,[4,6,7,8])]*2,{'M':18,'R':350,'J':100,'unused':2},True),
 ('J122',[(30,[0,1,2])]*2+[(31,[0,1,2])]*2,{'M':12,'R':366,'J':122},True),
 ('largest5',[(24,[0,0,1,1,2])]+[(26,[0,1,2])]*3,{'M':17,'R':354,'J':102,'largest':5},True),
 ('below_M',[(28,[0,1,2])]*3,{'M':9,'R':252,'J':84},False),
 ('above_R',[(27,[0,1,2])]*2+[(30,[4,6,7,8])]*2,{'R':402,'J':114},False),
 ('below_J',[(24,[0,1,2])]*2+[(25,[4,6,7,8])]*2,{'R':344,'J':98},False),
 ('above_J',[(31,[0,1,2])]*4,{'R':372,'J':124},False),
 ('cross_frontier',[(28,[0,1,4])]*4,{'M':12,'R':336,'J':112,'confined':False},False),
 ('threshold24',[(24,[0,1])],{'M':1,'R':48,'J':24},False),
 ('threshold23',[(23,[0,1])],{'M':0,'R':0,'J':0},False),
 ('largest6',[(24,[0,0,1,1,2,2])]+[(26,[0,1,2])]*3,{'largest':6},False)
 ]
 out=[];okay=True
 for name,spec,expected,event in cases:
  text=plant(spec);m,w=r.count(text);good=all(m[k]==v for k,v in expected.items()) and r.passes(m)==event
  out.append({'name':name,'expected':expected,'expected_MAPW':event,'actual':m,'MAPW':r.passes(m),'pass':good,'final_label':r.final_label({},controls=good,control_only=True)});okay &= good
 faults=[]
 # Each fault is actually applied, then baseline expectations enter same final consumer.
 t=plant([(24,[0,1])]);faults.append(('off_by_one_window',r.count(t,25)[0]['M']==1))
 t=plant([(28,[0,1,2])]*4);m,w=r.count(t);wrong=[(a,b,i+z,j+z,24) for a,b,i,j,n in w for z in range(n-23)];faults.append(('unmerged_windows',r.summarize(t,wrong)['M']==12))
 m,_=r.count(plant([(28,[0,1,4])]*4));faults.append(('confinement_ignored',not r.passes(m,conf=False)))
 m,_=r.count(plant([(27,[0,1,2])]*3+[(28,[0,1,2])]));faults.append(('wrong_R_band',r.passes(m,Rlo=328)))
 books=r.Books();stress=[];source_stats={}
 for law in ['C1','G3L','PROSE']:
  proposals=framing=nullframing=packing=0
  for i in range(32):
   p=r.generate(law,i,'controls',books);n=r.null(p,'controls') if law!='PROSE' else None
   exact=all(r.lcp(p['texts'][a],p['texts'][b])==k for a,b,k in r.TREE)
   null_exact=n is None or all(r.lcp(n['texts'][a],n['texts'][b])==k for a,b,k in r.TREE)
   good=exact and null_exact and [len(t) for t in p['texts']]==r.LENGTHS and not r.forbidden(p['texts'])
   good &= n is None or (n['atoms_preserved'] and n['texts']!=p['texts'])
   okay &= good;proposals+=p['proposals'];framing+=p['framing_retries']
   if n:nullframing+=n['framing_retries'];packing+=n['packing_rejections']
   stress.append({'law':law,'index':i,'all36_forks':exact,'null_all36_forks':null_exact,'pass':bool(good),'final_label':r.final_label({},controls=good,control_only=True)})
  source_stats[law]={'accepted':32,'source_proposals':proposals,'source_rejections':proposals-32,'framing_retries':framing,'null_framing_retries':nullframing,'null_packing_rejections':packing}
 p=r.generate('C1',0,'controls-fault',books)
 # Deliberately wrong null returns source, keeping every alignment; production null must move atoms.
 wrong_null={'texts':p['texts'].copy()};n=r.null(p,'controls')
 faults.append(('null_keeps_alignment',wrong_null['texts']!=p['texts'] and n['texts']!=p['texts']))
 frows=[{'name':n,'invariant_survived_fault':v,'final_label':r.final_label({},controls=v,control_only=True)} for n,v in faults]
 okay &= all(x['final_label']=='FAILED_CONTROL' for x in frows)
 result={'baseline_controls':out,'fork_controls':stress,'per_source':source_stats,'fork_nodes':list(r.CHILDREN),'rounds_used':1,'faults':frows,'pass':bool(okay),'final_label':r.final_label({},controls=okay,control_only=True),'public_generator_path':{'prefix_exact':all(r.lcp(p['texts'][a],p['texts'][b])==k for a,b,k in r.TREE),'lengths':[len(s) for s in p['texts']],'null_atoms_preserved':n['atoms_preserved']}}
 (P/'CONTROLS.json').write_text(json.dumps(result,indent=2)+'\n')
 (P/'generated/controls_render.md').write_text(result['final_label']+'\n'+'\n'.join(x['name']+': '+x['final_label'] for x in frows)+'\n')
 print(json.dumps({'pass':result['pass'],'bad':[x for x in out if not x['pass']],'faults':frows}))
 if not okay:raise SystemExit(1)
if __name__=='__main__':run()
