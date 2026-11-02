import json,pathlib,random,hashlib,datetime,time
import copied893 as r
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
 return out
