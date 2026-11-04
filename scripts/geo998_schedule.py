"""Serial research stages, never overlap numerical workers."""
from geo998_common import *
def main():
 # This queue starts only after the preceding A27gate/Eyepipeline exits.
 clock('extra_serial_queue_before')
 for script,args in [('geo998_port_controls.py',[]),('geo998_extra.py',['A30','pilot']),('geo998_arithmetic_controls.py',[]),('geo998_extra.py',['ARITH','pilot'])]:
  subprocess.run([sys.executable,str(ROOT/'scripts'/script),*args],check=True)
 clock('extra_serial_queue_checkpoint')
if __name__=='__main__':main()
