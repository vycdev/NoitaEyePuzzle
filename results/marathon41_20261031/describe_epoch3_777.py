print('777_DESCRIBE_EPOCH3_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,shutil
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import describe777 as DE
from campaign777 import *
ST1=DE.ST1
def correction():
 clock('late_descriptive_branch_correction_before');oldblock=ST1.BLOCK[:];ST1.BLOCK=[0,0,0,1,3,2,3,3,3];folder=G/'late_descriptive_branch';folder.mkdir(exist_ok=False);names=['EYE_LATE_ANATOMY.json','EYE_SUBBIN_MIDRANKS.json']
 for name in names:shutil.copy2(D/name,folder/name)
 old=read(D/'EYE_LATE_ANATOMY.json');sites=[(i,j,t,t-S.FORK[i,j])for i,j,t in S.BASE if 17<=t-S.FORK[i,j]<=32];ec=ST1.site_counts(sites);new=dict(old);new['counts']=ec
 for x in new['sites']:x['group']=ST1.group(x['i'],x['j'])
 new['role']='LATE_DESCRIPTIVE';save('EYE_LATE_ANATOMY.json',new);an={a:[]for a in ST1.ARMS};seen=collections.Counter();objects=[]
 for q in rows(SAVED/'packets.jsonl'):
  a=q['id']
  if a not in ST1.ARMS or seen[a]>=256:continue
  seen[a]+=1;ss=[]
  for i,j,f in S.TREE:
   for g in range(17,33):
    if f+g<min(L[i],L[j])and q['S'][i][f+g]==q['S'][j][f+g]:ss.append((i,j,f+g,g))
  an[a].append(ST1.site_counts(ss));objects.append(dict(trial=q['trial'],id=a,packet_object_hash=digest(q),source_hash=q['source_hash']))
  if all(seen[a]==256 for a in ST1.ARMS):break
 mids={a:{gr:{lag:{metric:dict(Eye=target[metric],midrank=(sum(x[gr][lag][metric]<target[metric]for x in an[a])+.5*sum(x[gr][lag][metric]==target[metric]for x in an[a]))/256,distribution=desc([x[gr][lag][metric]for x in an[a]]))for metric in ['raw','event','rank']}for lag,target in ll.items()}for gr,ll in ec.items()}for a in ST1.ARMS};prior=read(folder/'EYE_SUBBIN_MIDRANKS.json');assert objects==prior['objects'];assert ec['all']==old['counts']['all']and ec['without_two_pairs']==old['counts']['without_two_pairs'];save('EYE_SUBBIN_MIDRANKS.json',dict(role='LATE_DESCRIPTIVE',blocks=256,cells=mids,source_order=prior['source_order'],objects=objects))
 save('BRANCH_PARTITION_LATE_DESCRIPTIVE.json',dict(status='LATE_DESCRIPTIVE',old_partition=oldblock,correct_partition=ST1.BLOCK,source='results/near_copy_source_20261031/common767.py:14',source_sha256=sha(ROOT/'results/near_copy_source_20261031/common767.py'),reason='E3 belongs to the last branch under the pinned767/771 partition. Descriptive grouping only; no scorer, source, key, rule, menu, pilot/main measurement, power or verdict changes.',all_counts_unchanged=True,remove_two_pairs_unchanged=True,other_same_branch=ec['other_same_branch']['17-32'],cross_branch=ec['cross_branch']['17-32'],decision_credit=0))
def main():correction();DE.main()
if __name__=='__main__':main()
