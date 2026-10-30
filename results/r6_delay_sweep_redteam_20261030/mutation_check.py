"""Exercise actual reducer bin and opportunity mutations; post-main supplemental check."""
import datetime,json,pathlib
import independent as engine
from audit import OLD,loadlines
D=pathlib.Path(__file__).resolve().parent;p=next(x for x in loadlines(OLD/'generated/main/packets.jsonl') if x['id']=='R_6_1');baseline=engine.measure(p)
orig_bins=engine.BINS;engine.BINS=((0,5),(5,8),(8,16),(16,32),(32,64));wrong_bin=engine.measure(p);engine.BINS=orig_bins
orig_lag=engine.lag
def altered(S):
 h,o=orig_lag(S);o[0]+=1;return h,o
engine.lag=altered;wrong_op=engine.measure(p);engine.lag=orig_lag
assert wrong_bin['occupancy_1_4']!=baseline['occupancy_1_4'] and wrong_op['occupancy_1_4']!=baseline['occupancy_1_4']
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','timing':'before corrected pilot and repeated main','trial':p['trial'],'arm':p['id'],'early_correct':baseline['occupancy_1_4'],'early_wrong_bin':wrong_bin['occupancy_1_4'],'early_wrong_opportunities':wrong_op['occupancy_1_4']};(D/'MUTATION_CHECKPOINT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
