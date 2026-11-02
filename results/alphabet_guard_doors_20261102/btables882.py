from aseal882 import *
from doors882 import *
checkpoint('B_tables_before');rs=load('mainB');sel=read(D/'B_SELECTION.json')['selected'];write(D/'MAINB_COMPACT.json',compact(rs));z=primitivesB(rs,sel);complete=all(z['groups'][c+'_'+t]['n']==1024 and z['groups'][c+'_'+t+'_NULL']['n']==512 for c in sel for t in TEXTS);z.update(label=decideB(z,sel,complete=complete,kernel_status={a:q['status']for a,q in read(D/'KERNEL_SELECTION.json')['arms'].items()}),complete=complete,selected=sel,main_ran=True);write(D/'VERDICT_B.json',z);checkpoint('B_tables_complete',label=z['label'])
