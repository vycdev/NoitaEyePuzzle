from m102_1181_common import *
clock('stage2_start')
row=child('scripts/m102_1181_controls.py',[],120,'decoder_controls');assert row['reason']=='EXIT'
# A2 coordinator launches only one owned timed numerical child at a time.
subprocess.run([PY,'scripts/m102_1181_admission_v2.py','stage2'],check=True)
subprocess.run([PY,'scripts/m102_1181_flex.py'],check=True)
clock('stage2_flex_complete');checkpoint('stage2 copy screen flexibility certificates and unknown caps')
