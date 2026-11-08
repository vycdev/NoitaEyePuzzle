"""Own-child supervisor stand-ins only; no puzzle or other process access."""
import sys,time
mode=sys.argv[1]
if mode=='early':time.sleep(.02)
elif mode=='time':time.sleep(3)
elif mode=='memory':
 blob=bytearray(80*1024**2);time.sleep(2)
