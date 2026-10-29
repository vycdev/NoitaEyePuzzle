"""Explicitly artificial opportunity carriers, serialized through production reduction/report."""
import copy,json,sys,collections
from pathlib import Path
from reduce import reduce_groups,render,require,validate,relation,suffix
C=('background','copied_aligned','copied_misaligned','one_copied')
def make_group(i, identical=False, zero=False):
 arms={a:[{'states':[{'bank':False,'redirect':False} for _ in range(64)]} for _ in range(2)] for a in ('K0','LF4')}
 opp=[];counts={'K0':0,'LF4':0};early={'K0':0,'LF4':0}
 def add(c,kr,lr,lag, r1='R3',r2='different_reader'):
  t=len(opp); ar={}
  for name,ret,rel in [('K0',kr,r1),('LF4',lr,r2)]:
   ar[name]={'eligible':True,'lag':lag,'returned':ret,'relation':rel if ret else 'absent','historical_R2':False,'reader_equal':rel=='R3','raw_equal':False,'history_equal':False,'previous_equal':False,'depth':0}
   counts[name]+=int(ret);early[name]+=int(ret and lag<=8)
  opp.append({'i':0,'j':1,'t':t,'copyClass':c,'copy':None,'arms':ar})
 for cidx,c in enumerate(C):
  if zero:add(c,False,False,32);continue
  if identical:add(c,True,True,1,'R3','R3');add(c,False,False,8);continue
  add(c,True,True,1,'R2','R3');add(c,True,False,8,'R3');add(c,False,True,32,'R3','different_reader');add(c,False,False,32)
  if not identical:
   positive=(cidx==0 or (cidx>=2 and i<40));add(c,positive,not positive,8,'different_reader','R3')
 return {'id':i,'language':'en' if i%2==0 else 'fi','book':{'id':i%9},'arms':arms,'census':{'opps':opp,'pairs':[{'divergence':{'K0':1,'LF4':1}}], 'direct':counts,'e8':early}}
def main():
 dst=Path(sys.argv[1]);dst.mkdir(parents=True,exist_ok=True)
 plants=[make_group(i) for i in range(64)];zeros=[make_group(i,identical=True) for i in range(64)];empty=[make_group(100,zero=True)]
 for name,groups in [('planted',plants),('identical',zeros),('zero',empty)]:
  b=''.join(json.dumps(g,sort_keys=True,separators=(',',':'))+'\n' for g in groups);(dst/(name+'.jsonl')).write_text(b)
  loaded=[json.loads(line) for line in (dst/(name+'.jsonl')).read_text().splitlines()];require(loaded==groups,'fixture serialization');tab=reduce_groups(loaded);(dst/(name+'.json')).write_text(json.dumps(tab,sort_keys=True,indent=2)+'\n');(dst/(name+'.md')).write_text(render(tab))
  if name=='planted':
   a=tab['all'];require(a['gap']==32,'known net 32');require([a['provenance'][c]['net'] for c in C]==[64,-64,16,16],'known signed class shifts');require(a['signs']=={'positive':40,'zero':0,'negative':24},'known signs')
   for packet in a['packets']:
    expected=[1,-1,1 if packet['id']<40 else -1,1 if packet['id']<40 else -1]
    require([packet['class'][c].get('loss',0)-packet['class'][c].get('gain',0) for c in C]==expected,'individual class plant');require(packet['gap']==sum(expected),'individual planted gap')
   require('gap 32' in render(tab) and '| background | 128 | 64 |' in render(tab),'report planted shifts')
  elif name=='identical':require(tab['all']['gap']==0 and all(tab['all']['provenance'][c]['net']==0 and tab['all']['provenance'][c]['loss']==0 and tab['all']['provenance'][c]['gain']==0 for c in C),'identical zero')
  else:require(all(tab['all']['E8'][a]['missing']==1 for a in ('K0','LF4')) and all(tab['all']['provenance'][c]['signed_share'] is None for c in C),'zero denominator')
 # A deliberately different eligibility grid contributes independently to the signed gap.
 asymmetric=make_group(999,zero=True);event=asymmetric['census']['opps'][0];event['arms']['K0'].update({'eligible':True,'returned':True,'relation':'R3'});event['arms']['LF4'].update({'eligible':False,'lag':None,'returned':False,'relation':'absent'});asymmetric['census']['direct']['K0']=1;asymmetric['census']['e8']['K0']=0
 result=reduce_groups([asymmetric])['all'];require(result['gap']==1 and result['provenance']['background']['eligibility']==1,'signed eligibility')
 # Independent small-state physical relation cases and unequal/empty suffixes.
 s={'deck':[0,1,2], 'history':[], 'previous':-1,'output':0,'effective':0,'raw':0};t=copy.deepcopy(s)
 require(relation(s,t)['relation']=='R2','strict R2');t['previous']=2;z=relation(s,t);require(z['historical_R2'] and z['relation']=='R3','previous output distinction')
 t['history']=[1];require(suffix([],t['history'])==0,'empty history');s['history']=[3,4,5,6];t['history']=[5,6];require(suffix(s['history'],t['history'])==2,'unequal history')
 print(json.dumps({'status':'PASS','artificial_carriers':129,'signed_class_nets':[64,-64,16,16],'planted_gap':32,'identical_gap':0,'zero_E8_undefined':True}))
if __name__=='__main__':main()
