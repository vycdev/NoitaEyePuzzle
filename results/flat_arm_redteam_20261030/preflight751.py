from audit751 import *
from extra_saved751 import main as saved_r63
from controls751 import controls
from power_controls751 import main as power_controls
from prepipeline751 import main as pipeline
from stage0751 import main as saved_tables

def main():
 clock('stage1_final_controls_before');saved_r63();controls();power_controls();pipeline();saved_tables();save('STAGE1_CHECKPOINT.json',{'status':'PASS','utc':clock('stage1_complete')['utc'],'factories_match':True,'saved_numerical_fault':False,'all_before_first_stage2':True});print('PREFLIGHT PASS',flush=True)
if __name__=='__main__':main()
