"""Whole-family puzzle census and unchanged1076 English selector."""
from ph1102_models import *
TABLE=ROOT/'generated/fs1076/selector27.bin'
defs(ROOT/'scripts/bs1094_select.py',{'scores','ranked'},globals())
def sweep(ct,members,label,budget=600):
 tick=time.monotonic();rows=[];ws={};unresolved=0
 for j,ent in enumerate(members):
  m=ent['member'];left=budget-(time.monotonic()-tick)
  if left<=0:
   rows.extend(dict(member=e['member'],status='UNRESOLVED_PACKET_BUDGET',classes=0) for e in members[j:]);unresolved+=len(members)-j;break
  o=census(m,ct,min(30,left),65536);p=G/f'outputs/{label}_{j}.json';write(p,o)
  rows.append(dict(member=m,status=o['status'],classes=o['classes'],seconds=o['seconds'],output=pin(p)))
  if o['status']!='COMPLETE':unresolved+=1;continue
  for w in o['witnesses']:
   v=dict(w,member=m);key=tuple(map(tuple,w['text']))
   if key not in ws or (v['naming'],m['name'])<(ws[key]['naming'],ws[key]['member']['name']):ws[key]=v
 obj=dict(status='COMPLETE' if not unresolved else 'UNRESOLVED',witnesses=sorted(ws.values(),key=lambda w:(w['text'],w['naming'],w['member']['name'])),classes=len(ws))
 up=G/f'outputs/{label}_union.json';write(up,obj);rp=G/f'outputs/{label}_members.json';write(rp,rows);sel,order=ranked(obj,label)
 return dict(label=label,member_calls=pin(rp),union=pin(up),unresolved=unresolved,legal_classes=len(ws),member_statuses=dict(collections.Counter(r['status'] if r['status']!='COMPLETE' else 'NONEMPTY' if r['classes'] else 'EMPTY' for r in rows)),selection=sel,seconds=time.monotonic()-tick)
def build():
 assert sha(TABLE)==TABLE_SHA
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fs1076_score.cpp'),'-o',str(G/'score')],check=True)
if __name__=='__main__':build()
