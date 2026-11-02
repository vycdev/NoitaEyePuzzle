from common887 import *
assert all(q['auc']>=.8 for q in read(D/'POSITIVE_CHECK.json')['AUC'].values())
checkpoint('stage2_nulls_before',n_per_arm_setting_text=768,train_per_cell=256,test_per_cell=512)
for stage in ['null_W','null_K']:
 subprocess.run(['/Users/vycdev/eyeloop/venv/bin/python','-B',str(D/'runner887.py'),stage,'768'],check=True)
subprocess.run(['/Users/vycdev/eyeloop/venv/bin/python','-B',str(D/'control887.py')],check=True)
