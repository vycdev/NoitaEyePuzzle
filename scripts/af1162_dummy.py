"""Memory/time supervisor preflight children; synthetic allocation only."""
import sys,time
kind=sys.argv[1]
if kind=='small':
    data=bytearray(200*1024**2);time.sleep(1)
elif kind=='large':
    data=[]
    for _ in range(26):
        data.append(bytearray(50*1024**2));time.sleep(.08)
    time.sleep(5)
elif kind=='sleep':time.sleep(10)
else:raise ValueError(kind)
