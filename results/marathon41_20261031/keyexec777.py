print('777_KEY_EXEC_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import subprocess,sys,pathlib,os,time
D=pathlib.Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),EDIT_NAMESPACE='777000000')
p=subprocess.Popen(['node',str(D/'keys777.cjs'),*sys.argv[1:]],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);p.stdin.close();out=p.stdout.read();rc=p.wait();sys.stdout.buffer.write(out);print('777_KEY_EXEC_CPU',time.process_time(),flush=True);raise SystemExit(rc)
