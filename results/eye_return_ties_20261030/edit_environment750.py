from common750 import *
p=P/'environment750.py';s=p.read_text().replace("inherited_nice=os.nice(0)","inherited_nice=os.getpriority(os.PRIO_PROCESS,0)");p.write_text(s)
x=load(P/'REPAIRS.json');x['preblock_no_value'].append(dict(reason='Environment-only nice(0) read-intent syscall was sandbox-denied; switched to read-only getpriority for own process. No measurement or setting changed.'));save('REPAIRS.json',x)
