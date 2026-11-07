"""Supervisor-only resource preflight, no puzzle inputs."""
import sys,time
mode=sys.argv[1]
if mode=='normal':
    data=bytearray(200*2**20);time.sleep(.8)
elif mode=='memory':
    data=[]
    for _ in range(12):data.append(bytearray(100*2**20));time.sleep(.1)
    time.sleep(5)
else:time.sleep(15)
