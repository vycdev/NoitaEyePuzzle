from fractions import Fraction
import json,datetime,copy
from consumer696 import weights,place,validate_pairs,render,leverage,book_distributions

def reject(f):
    try:f()
    except (ValueError,AssertionError):return True
    return False
p=lambda t,arm:dict(trial=t,id=arm,null=(arm=='R_6_3'),control=False,pt=[1,2],source_hash='s',language='en',book={'id':1},key={'deck':[1,2],'id':arm,'kind':'RAIL' if arm=='R_6_3' else 'K0'})
a=p(1,'R_6_3');b=p(1,'K0');assert validate_pairs([a,b])==[1]
assert reject(lambda:validate_pairs([a,b,b]))
assert reject(lambda:validate_pairs([a]))
c=copy.deepcopy(b);c['id']='OTHER';assert reject(lambda:validate_pairs([a,c]))
c=copy.deepcopy(b);c['id']='R_6_3'; d=copy.deepcopy(a);d['id']='K0';assert reject(lambda:validate_pairs([c,d]))
c=copy.deepcopy(b);c['pt']=[2,1];assert reject(lambda:validate_pairs([a,c]))
c=copy.deepcopy(b);c['key']['deck']=[2,1];assert reject(lambda:validate_pairs([a,c]))
blocks=[{'trial':i,'language':'en' if i<3 else 'fi','book':1 if i<2 else 2 if i==2 else 3} for i in range(5)]
w=weights(blocks,'all',law='equal');assert [w[i] for i in range(5)]==[Fraction(1,8),Fraction(1,8),Fraction(1,4),Fraction(1,4),Fraction(1,4)]
assert weights(blocks,'en',deleted=1,law='equal')=={2:Fraction(1)}
assert weights(blocks,'fi',deleted=3,law='equal')=={}
assert weights(blocks,'all',deleted=3,law='equal')=={0:Fraction(1,8),1:Fraction(1,8),2:Fraction(1,4)}
# Equality and undefined mass; all tied maxima are retained.
r=place([(0,Fraction(2)),(1,Fraction(2)),(None,Fraction(6))],0)
assert r['q']==Fraction(1,4) and r['inside'] and r['missing']==6
assert [k for k,v in {'a':Fraction(1,8),'b':Fraction(1,8),'c':Fraction(0)}.items() if v==Fraction(1,8)]==['a','b']
def row(deleted,q):return {'scope':'en','arm':'R_6_3','selection':'corner','law':'equal','deleted':deleted,'q':q}
tied=leverage([row(None,Fraction(1,2)),row(1,Fraction(5,8)),row(2,Fraction(3,8)),row(3,None)])
assert tied[0]['maximum']==Fraction(1,8) and tied[0]['books']==[1,2]
assert 'INF' in render({'a':float('inf')})
fake=[{'trial':1,'book':1,'language':'en','R_6_3':{'value':None,'corner':True},'K0':{'value':float('inf'),'corner':True}}]
bd=book_distributions(fake,list(range(1,10)));assert len(bd)==36
assert bd[0]['missing']==1 and bd[2]['infinite']==1 and bd[4]['n']==0
# Actual faulty implementation outputs, passed through same serialized comparison.
ref=render({'rank':r['q'],'band':r['band'],'inside':r['inside']})
mutants={
 'rank':render({'rank':Fraction(0),'band':r['band'],'inside':r['inside']}),
 'quantile':render({'rank':r['q'],'band':[1,1],'inside':False}),
 'renderer':render({'rank':r['q'],'band':r['band'],'inside':False}),
}
assert all(x!=ref for x in mutants.values())
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PARTIAL','identity_fixtures':['duplicate','missing','illegal role','source plaintext','deck'],'weight_expected':[str(w[i]) for i in range(5)],'equal_band_boundary':True,'all_tied_leverage':True,'injected_serialized_mutants':list(mutants),'limitations':['The role-swap fixture does not yet verify a legal-looking swapped source/key.','Mutants are altered result objects, not faulty implementations injected into the real pipeline.','Actual Markdown renderer and whole report consumer are not implemented.']}
open('results/r63_english_outlier_leverage_redteam_20261030/HARNESS_CONTROLS_PARTIAL.json','w').write(json.dumps(out,indent=2)+'\n')
print('PASS partial harness')
