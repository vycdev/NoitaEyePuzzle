from m103_1187_models import *
def main():
 clock('stage2_A2c_before');cr=child('scripts/m103_1187_column.py',['power'],60,'column_power');assert cr['reason']=='EXIT';rows=[]
 a2={x['name']:x for x in read(R/'A2_1187.json')}
 for name in DESIGNS:
  out=G/f'outputs/column_{name}.json';cr=child('scripts/m103_1187_column.py',[name,out],60,'column_'+name)
  assert out.exists(),cr;x=read(out);rows.append(x);write(R/'A2C1187.json',rows)
 clock('stage2_A2c_complete',passing=sum(x['verdict']=='PASS' for x in rows));checkpoint('stage2 fresh English Finnish column bands and declared power limitation')
if __name__=='__main__':main()
