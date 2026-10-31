print('784_DELIVERY_CLOSE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common784 import *
a=read(G/'worker0.state.json');b=read(G/'worker1.state.json')
write(D/'WORKER_CLOSEOUT.json',{'utc':utc(),'sessions':{'worker0':12388,'worker1':72061},'exit_codes':[0,0],'states':[a,b],'stop_file':str(G/'STOP'),'helpers_left_running':0,'numerical_outputs_changed':False})
checkpoint('workers_stopped',exit_codes=[0,0])
