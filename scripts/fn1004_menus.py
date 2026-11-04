"""Frozen real Finnish roles and canonical capped exact puzzle menus."""
from fn1004_common import *
from fn1004_tree import prefix,census,tuples
from fn1004_tree_recount import census as recount
from fn1004_counts import unique_total,d1
from fn1004_projection import projected_prefix
OLD=ROOT/'results/marathon72_1002_20261104'
SPECS=[('KAL_FI_R2_A30','KAL_FI','R2',30),('KANTELETAR_R2_A30','KANTELETAR','R2',30),('KAL_FI_R2_A27','KAL_FI','R2',27),('KAL_FI_R1_A27','KAL_FI','R1',27)]
def build(arm,source,rep,A,model='M61_A4'):
 shape=SHAPES['A1'if model=='M61_A1'else'A4'];rows=read(G/f'windows_{source}_{rep}_{A}.json');c=census(rows,shape);assert recount(rows,shape)['total']==c['total'];total=unique_total(rows,shape=shape)
 if model=='M61_A1':
  lookup={r['line']:r for r in rows};total=len({tuple(lookup[k]['text'][:n]for k,n in zip(ls,shape))for ls in tuples(rows,shape)})
 # Pinned p95 price for real+D1+10%D2, with660s reserved for one60+600s call ladder inside the30min Eye budget.
 price=next(x for x in read(OLD/'PRICE1002.json')['rows']if x['A']==A)['p95'];cap=math.floor((1800-660)/(2.1*price));n=min(max(0,total-2),cap)
 enum=projected_prefix if model=='M61_A1'else prefix
 es,cc,visits=enum(rows,n+2,shape)if total else([],c,0)
 for rank,e in enumerate(es,1):e.update(id=f'{arm}:{rank}',source=source,representation=rep,A=A,kind='real',rank=rank)
 reserved=es[:2];real=es[2:];D1=d1(real,A,1004100000)
 enrows=read(OLD/'generated'/f'windows_KAL_EN_R0_{A}.json');need=max(100,math.ceil(len(real)/10));pool,_,_=enum(enrows,1000+need,shape)
 oldsignatures={tuple(e['prefixes'])for a in [27,30]for e in read(OLD/'generated'/f'menu_A{a}.json')['real']if e.get('source')=='KAL_EN'};seen={tuple(e['prefixes'])for e in real+D1};D2=[]
 for rank,e in enumerate(pool,1):
  if rank<=1000 or tuple(e['prefixes'])in oldsignatures or tuple(e['prefixes'])in seen:continue
  e.update(id=f'D2:{arm}:{rank}',source='KAL_EN',representation='R0',A=A,kind='D2',rank=rank);D2.append(e);seen.add(tuple(e['prefixes']))
  if len(D2)==need:break
 if len(D2)<need:D2=[]
 m=dict(real=real,D1=D1,D2=D2);write(G/f'menu_{arm}.json',m);write(G/f'reserved_{arm}.json',reserved)
 item=dict(arm=arm,source=source,representation=rep,A=A,model=model,shape=shape,counts=c,distinct_total=total,real=len(real),D1=len(D1),D2=len(D2),reserved=len(reserved),beyond_cap=max(0,total-2-len(real)),canonical_real_ranks=[3,2+len(real)],cap=cap,price_p95=price,predicted_eye_seconds=(2*len(real)+len(D2))*price,reserved_ladder_seconds=660,menu_sha256=sha(G/f'menu_{arm}.json'),reserved_sha256=sha(G/f'reserved_{arm}.json'),decoy_mode='D1_D2'if D2 else'D1_ONLY',order='real canonical tier/position rank, D1 parent order, D2 canonical KAL_EN R0 rank>1000',status='READY'if real and len(reserved)==2 else'NO_ENTRIES')
 if model=='M61_A1':item.update(power_real_distinct=len(real),power_real_slots=999,padding='Seeded shuffledcycles ofdistinctrealpool; freshD1renaming perslot. Repeatcalls addnodistinctsourcecoverage.')
 print('MENU_BUILT',arm,len(real),len(D1),len(D2),total,flush=True)
 return item

def main():
 clock('stage2_menus_before');arms=[build(*s)for s in SPECS]
 # Freeze each A30 fallback's own 211-letter recount and canonical menu now.
 fallback=[build(s[0]+'_A1',s[1],s[2],s[3],'M61_A1')for s in SPECS if s[3]==30]
 write(R/'MENU1004.json',dict(arms=arms,fallbacks=fallback,before_power=True,short_pool_rule='For sourcepools with<999distinctwrongrealentries, pad999realcallslots using seededshuffledcycles, freshD1renaming perslot; preserve2100totalcalls. Eye menu remainsunique. Thisimplementationrule isfrozenbefore anyfreshplant. Repeatedcalls arenotindependentfalsehitsamples.',submenus='Seeded 2100 calls: truth+999 real,1000 D1,100 D2. D1-only fallback:2100 calls truth+999real+1100independent D1.',seeds=dict(D1=1004100000,submenu='1004200000+10000*arm_index+plant; gate offset1000000; null offset2000000'),cap_rule_sha256=sha(R/'CAPS1004.json')))
 write(R/'REQUEST_DRAFT_1004.json',dict(submitted=False,candidates=[dict(arm=a['arm'],model=a['model'],start_rank=3+a['real'],end_rank=a['distinct_total'],entries=a['beyond_cap'],menu_sha256=a['menu_sha256'])for a in arms+fallback if a['beyond_cap']],note='Unsubmitted long-job candidate only; no jl964 interaction'))
 clock('stage2_menus_checkpoint',arms=[{k:a[k]for k in ['arm','real','D1','D2','beyond_cap','status']}for a in arms+fallback])
if __name__=='__main__':main()
