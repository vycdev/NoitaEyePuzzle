from audit751 import *
from authenticate751 import main as authenticate
from boundary751 import main as boundaries
from campaign751 import main as campaign

def main():
 authenticate();boundaries()
 for p in D.glob('*.py'):compile(p.read_text(),str(p),'exec')
 save('STAGE1_FINAL_CHECKPOINT.json',{'status':'PASS','utc':clock('stage1_all_controls_complete')['utc'],'law':'KEY_FACTORY_LAW.json','whole_pipeline':'PRE_STAGE2_PIPELINE.json','all_labels':'CONSUMER_CONTROLS.json','boundaries':'BOUNDARY_CONTROLS.json','committed_pins':'AUTHENTICATION.json','no_fresh_cipher_block_yet':True});campaign()
if __name__=='__main__':main()
