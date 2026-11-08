import sys,time
if sys.argv[1]=='exit':pass
elif sys.argv[1]=='early':time.sleep(.05)
elif sys.argv[1]=='memory':
 a=bytearray(64*1024**2);time.sleep(3)
else:time.sleep(3)
