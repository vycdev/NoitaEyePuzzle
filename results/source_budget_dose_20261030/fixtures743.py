from common743 import *
def primitive(t,arm,corner=False,j=40,q=False):
 lag=[0]*64;lag[1]=4;lag[5]=12;lag[10]=20;lag[20]=30
 sizes=([3]*81+[4]*30) if q else [3]*j
 return C.derive({'trial':t,'id':arm,'language':'en' if t%2==0 else 'fi','book':'fixture','lag':lag,'opportunities':[36]*64,'raw':[72,60]+[0]*61,'component_sizes':sizes,'closure_status':'EXACT','triangle_failures':0,'doubles':0,'passages':18 if corner else 17,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25,'H':18 if corner else 17,'opening':{'removed':[0]*63,'dedup':[0]*63,'removed_opp':[36]*63,'dedup_opp':[36]*63,'within_opening':[0]*63},'Lmax':3,'runs13':0,'mask_exact':False,'passage_lengths':[25]*(18 if corner else 17)})
def state(**kw):
 d={'validation_mismatches':0,'unfinished_verdict_entries':0,'wrong_value_logic_fixes':0,'power_lower':.95};d.update(kw);return d
def cohort(cells,n=128,mode='CANDIDATE'):
 rows=[]
 for t in range(n):
  for a in BASES:rows.append(primitive(t,a,t<3,j=40))
  for a in cells:rows.append(primitive(t,a,t<40 if mode!='NONE' else t<3,j=111 if mode=='PARTIAL' else 20 if mode=='MAP_TRADEOFF' else 40,q=mode not in ('PARTIAL','MAP_TRADEOFF','NONE') and t<40))
  for a in BASES+tuple(cells):rows.append(primitive(t,a+'_NULL',mode=='NULL_REACHES' and t<40,j=40))
 return rows
def independent_curves(S,wrong=False):
 same=[0]*64;cross=[0]*64;opp=[0]*64;co=[0]*64
 for i in range(9):
  for j in range(i+1,9):
   a,b=S[i],S[j];d=next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
   for g in range(1,65):
    t=d+g
    if t<min(len(a),len(b)):opp[g-1]+=1;same[g-1]+=a[t]==b[t]
    if t+8<=len(a):co[g-1]+=1;cross[g-1]+=any(a[t:t+8]==b[u:u+8] for u in range(d+1,len(b)-7) if wrong or u!=t)
 return {'same':same,'cross':cross,'opp':opp,'crossOpp':co}
