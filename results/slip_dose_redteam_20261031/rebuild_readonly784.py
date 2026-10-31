print('784_READONLY_REBUILD_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import runpy,sys
import common784 as C
original_write=C.write
def locator_write(p,x):
    if C.Path(p).name=='first_difference_packet.json':
        return original_write(C.G/'first_difference_locator.json',{k:x[k] for k in ['trial','id','packet_hash','source_hash']}|{'origin':str(C.OLD/'main/packets.jsonl')})
    return original_write(p,x)
C.write=locator_write
sys.argv=[str(C.D/'rebuild784.py')]
runpy.run_path(sys.argv[0],run_name='__main__')
