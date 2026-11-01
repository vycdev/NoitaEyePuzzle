print('790_CONDITIONAL_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from census790 import *
def summarize_pairs(pairs):
 out=dict(n=len(pairs),own_base={side:{ep:event(sum(r['_p'][ep]and r['_p']['base']for r in ([x for x,y in pairs]if side=='a'else[y for x,y in pairs])),sum(r['_p']['base']for r in ([x for x,y in pairs]if side=='a'else[y for x,y in pairs])))for ep in ['old','merged']}for side in ['a','b']},base_2x2={},joint_base5={})
 for mask in ['base','base5','base5F']:
  both=[(x,y)for x,y in pairs if x['_p'][mask]and y['_p'][mask]]
  out['joint_base5'][mask]=dict(n=len(both),endpoints={ep:paired([x['_p'][ep]for x,y in both],[y['_p'][ep]for x,y in both])for ep in ['old','merged']})
 for i,j in itertools.product([False,True],repeat=2):out['base_2x2'][str(int(i))+str(int(j))]=sum(x['_p']['base']==i and y['_p']['base']==j for x,y in pairs)
 return out

def main():
 clock('conditional_supplement_before');by=load();allout={};nullbands={}
 for study,rr in by.items():
  for a,b in PAIRS[study]+[(n.removesuffix('_NULL'),n)for n in NULL[study]]:
   pp=join(rr,a,b)
   for tag,pairs in [('all',pp)]+[(l,[(x,y)for x,y in pp if x['language']==l])for l in ['en','fi']]+[('book/'+str(bk),[(x,y)for x,y in pp if x['book']==bk])for bk in sorted({x['book']for x,y in pp})]:
    allout[study+'/'+a+':'+b+'/'+tag]=summarize_pairs(pairs)
    if b==a+'_NULL':
     q={}
     for i,j in itertools.product([False,True],repeat=2):
      sub=[(x,y)for x,y in pairs if x['_p']['base_hits']['S2_band']==i and y['_p']['base_hits']['S2_band']==j]
      q[str(int(i))+str(int(j))]=dict(n=len(sub),parent_base=sum(x['_p']['base']for x,y in sub),null_base=sum(y['_p']['base']for x,y in sub),events={ep:paired([x['_p'][ep]for x,y in sub],[y['_p'][ep]for x,y in sub])for ep in ['old','merged','CM5F','CMm5']})
     nullbands[study+'/'+a+'/'+tag]=q
 save('CONDITIONAL_ALL.json',dict(comparisons=allout,null_S2_bands=nullbands,scope='RETROSPECTIVE_DESCRIPTIVE; conditioning may select different populations; common support zero => UNDEFINED; K0 owns a different source law.'),G)
 save('CONDITIONAL_CONTRASTS.json',dict(comparisons={k:v for k,v in allout.items()if k.endswith('/all')},null_S2_bands={k:v for k,v in nullbands.items()if k.endswith('/all')}));clock('conditional_supplement_checkpoint',comparisons=len(allout),null_strata=len(nullbands))
if __name__=='__main__':main()
