import sys,time
if sys.argv[1]=='sleep':time.sleep(30)
else:
 b=bytearray(int(sys.argv[1])*1024**2)
 for j in range(0,len(b),4096):b[j]=1
 time.sleep(1)
