"""Finite resource preflights; touches allocated pages, one thread."""
import sys,time
if sys.argv[1]=='sleep':time.sleep(10)
else:
    total=200 if sys.argv[1]=='small' else 1408
    pages=[]
    for _ in range(0,total,16):pages.append(bytearray(16*1024**2));time.sleep(.035)
    time.sleep(.6)
