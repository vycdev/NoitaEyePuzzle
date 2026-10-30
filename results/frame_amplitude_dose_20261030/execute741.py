"""One serial stage driver; no source draw before ready authorization."""
from run741 import *

def run():
 assert load(D/'FIRST_BLOCK_AUTHORIZATION.json')['status']=='PASS';checkseal('PRE_BLOCK_SEAL.json')
 if not map_control():return
 mass_arms();chosen=screen()
 if chosen:
  live=pilot(chosen)
  if live:
   from main741 import power_and_main
   power_and_main()
 from delivery741 import run as validate
 validate()
 from finish741 import main as finish
 finish()
if __name__=='__main__':run()
