print('788_FAULT_SUPPLEMENT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from tables788 import *
import decision788 as DEC
def run():
 checkpoint('fault_supplement_before');p=G/'fixtures/A_K0ARC_CATCHES.json';rs=read(p);s=copy.deepcopy(state());s.update(complete=True,instrument=True,power_A=True,power_B=True,power_C=True,built={a:True for a in PRIMARY+REPORT});old=state();tests=[]
 # Valid complete measurement rows with opposite CMm5 and LATE5 rankings.
 flipped=[]
 for r in rs:
  r=copy.deepcopy(r)
  if r['id']=='K0A_FSL':
   r['bins']=[4,11,17,34,17];r['lag']=[0]*64
   for off,v in zip([0,4,8,16,32],r['bins']):r['lag'][off]=v
   r['S2']=66;r['E8']=15/66;r=RED.regate(r)
  flipped.append(r)
 ex=dict(Counter(r['id']for r in flipped));validate(flipped,ex,'fixture');right=primitive(flipped)['K'];wrong=max(['K0A_F1L','K0A_FSL'],key=lambda a:sum(r['LATE5']for r in flipped if r['id']==a));assert(right,wrong)==('K0A_F1L','K0A_FSL');tests.append(dict(name='valid rows, real LATE5-based wrong key selector',correct=right,wrong=wrong,rows_hash=digest(flipped)))
 for field in ['Omega','b']:
  bad=copy.deepcopy(rs)
  for r in bad:
   if r['id']!='K0A_F1L':continue
   j=r['index'];high=j in [0,1]
   if field=='b':r['b']=130 if high else 90
   else:
    gc=[(10 if high else 14)if v%2==0 else(14 if high else 10)for v in range(11)];r.update(gap_counts=gc,gaps64=gc+[1]*52,gaps_total64=sum(gc)+52,Omega=sum(gc[1::2])/sum(gc))
  validate(bad,ex,'fixture');seal(s);correct=finalizer(bad,ex,'fixture')['A'];saved=DEC.place;DEC.place=DEC.mid
  try:wrong=finalizer(bad,ex,'fixture')['A']
  finally:DEC.place=saved
  assert correct!='K0ARC_CATCHES'and wrong=='K0ARC_CATCHES';tests.append(dict(name=field+' actual one-sided wrong consumer',correct=correct,wrong=wrong,rows_hash=digest(bad)))
 seal(old);main=readrows('main');before=finalizer(main,expected('main'),'main',read(D/'PLAN_EXPECTATIONS.json'));assert before==read(D/'FINAL_LABEL.json')['pooled'];assert canonical(primitive(main))==canonical(read(G/'tables/main_tables.json')['primitives'])
 # Instrument references are unchanged782 controls. Their complete fresh-path
 # independent observer check was late, so recount every already-drawn pilot
 # reference row and prove the exact gate contingencies unchanged.
 pilot=readrows('pilot');pb={(r['trial'],r['id']):r for r in pilot};fresh=[]
 for slot in [0,1]:
  for line in(G/'pilot'/f'part{slot}'/'packets.jsonl').open():
   p=json.loads(line)
   if p['id']not in ['K0_W1','R63_W2']:continue
   r=copy.deepcopy(pb[p['trial'],p['id']]);graph=IN.graph(p['S']);ret=IN.returns(p['S']);run5=graph['largest']<=5 and graph['n5']>=12;bin1=ret['bins'][0]<=6;assert run5==r['RUN5']and bin1==r['gates']['bin1'];r.update(RUN5=run5,bin1=bin1);fresh.append(r)
 inst=dict(K0_RUN5=paired(fresh,'K0_W1','R63_W2','RUN5'),R63_bin1=paired(fresh,'R63_W2','K0_W1','bin1'));inst['passed']=all(inst[k]['p']<.01 for k in ['K0_RUN5','R63_bin1']);assert canonical(inst)==canonical(read(D/'INSTRUMENT.json'))
 write(D/'FAULTY_CONSUMERS_SUPPLEMENT.json',dict(status='BOOKKEEPING_SLIP',late_VERDICT_controls=True,tests=tests,all_main_rows=len(main),main_row_hash=digest(main),all_already_drawn_primitives_identical=True,measurements_changed=0,labels=before,instrument_reference_full_path='The8-packet rehearsal covered defined primary/null/report cells; complete fresh instrument-reference observer control was later. Every512 reference row now independently recounted; all256 paired gate values identical. Their physical/source/object replay also passes.',instrument_reference_rows=len(fresh),instrument_identical=inst))
 checkpoint('fault_supplement_complete')
if __name__=='__main__':run()
