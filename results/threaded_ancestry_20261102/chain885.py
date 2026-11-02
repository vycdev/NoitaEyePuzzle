from common885 import *
for script in ['arithmetic885.py','controls885.py','census885.py']:
 clock('launch_'+script)
 subprocess.run([sys.executable,'-I','-S','-B','-u',str(D/'boot885.py'),str(D/script)],check=True)
