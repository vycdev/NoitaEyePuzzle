from controls751 import *

def main():
 exact=[{'Omega':5/11,'O':60,'V':72} for _ in range(1024)];assert omega(exact)['p']==1 and not omega(exact)['OUT']
 low=[{'Omega':.05,'O':1,'V':19} for _ in range(1024)];assert omega(low)['OUT'] and not omega(low[:1023])['OUT']
 state=dict(controls_done=True,logic_repairs=0,complete=True,numeric_fault=False,instrument=True,powered=True,two_sided_run=True);rs=fixture_rows(js={'K0_LOW':-5});z,out=serialized_final(rs,state);assert out['natural']=='LOW_HOLDS';save('BOUNDARY_CONTROLS.json',{'status':'DONE','Omega_exact_target_inclusive':True,'Omega_OUT_minimum_n1024':True,'paired_J_minus5_inclusive':True,'labels':out})
if __name__=='__main__':main()
