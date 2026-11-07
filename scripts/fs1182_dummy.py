import sys,time
if sys.argv[1]=='sleep':time.sleep(10)
else:
 n=200 if sys.argv[1]=='small' else 1408
 pages=[]
 for i in range(n//8):pages.append(bytearray(8*1024**2));time.sleep(.02)
 time.sleep(.5)
