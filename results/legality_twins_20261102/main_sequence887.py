from common887 import *
assert read(D/'CONTROLS.json')['passed']
checkpoint('stage3_pilot_before')
steps=[['prepilot_replay887.py'],['runner887.py','pilot','256'],['analyze887.py','pilot'],['runner887.py','main_train','1024'],['runner887.py','main_test','1024'],['analyze887.py','main'],['recount_runner887.py'],['place887.py']]
for args in steps:
 assert elapsed()<11400,'closeout reserve'
 subprocess.run(['/Users/vycdev/eyeloop/venv/bin/python','-B',str(D/args[0]),*args[1:]],check=True)
