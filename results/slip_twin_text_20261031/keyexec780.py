print('780_KEY_EXEC_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,subprocess,pathlib,os,time
D=pathlib.Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),UV_THREADPOOL_SIZE='1')
p=subprocess.Popen(['node','--single-threaded','--v8-pool-size=1','--report-on-fatalerror','--report-directory='+str(D/'generated/tmp'),str(D/'keys780.cjs'),*sys.argv[1:]],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);p.stdin.close();out=p.stdout.read();rc=p.wait();sys.stdout.buffer.write(out);print('780_KEY_EXEC_CPU',time.process_time(),flush=True);raise SystemExit(rc)
