from m103_1187_common import *
from m103_1187_models import DESIGNS

def main():
 clock('stage2_build_before');cr=child('scripts/m103_1187_build.py',[],100,'build');assert cr['reason']=='EXIT'
 cr=child('scripts/m103_1187_controls.py',[],120,'controls');assert cr['reason']=='EXIT'
 cr=child('scripts/m103_1187_readability.py',[],100,'readability');assert cr['reason']=='EXIT'
 clock('stage2_A1_before');a1=[]
 for name in DESIGNS:
  out=G/f'outputs/a1_{name}.json';cr=child('scripts/m103_1187_admission.py',['a1',name,out],25,'a1_'+name)
  x=read(out) if out.exists() else dict(verdict='CAP',reason=cr['reason']);a1.append(dict(name=name,**x));write(R/'A1_1187.json',a1)
 clock('stage2_A2_before');a2=[]
 for x in a1:
  if x['verdict']!='WITNESS':continue
  name=x['name'];out=G/f'outputs/a2_{name}.json';cr=child('scripts/m103_1187_admission.py',['pairs',name,out],100,'a2_'+name)
  y=read(out) if out.exists() else dict(verdict='CAP',reason=cr['reason']);a2.append(dict(name=name,**y));write(R/'A2_1187.json',a2)
 clock('stage2_A1_A2_complete');checkpoint('stage2 exact engine controls and positive admission copy pairs')
if __name__=='__main__':main()
