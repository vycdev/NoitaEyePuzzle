"""Previously frozen LDS/ANNEAL companion on primary-failed c0 roles."""
from fs1020_common import *
from fs1020_search import call
from fs1020_pilot import summarize,grade

def main():
    checkpoint('stage2_secondary_before')
    role_status=read(R/'PILOT1020.json')['roles'];failed=[r['role']for r in role_status if not r['pass_pilot']]
    cases=[p for p in read(R/'PILOT_INPUT_SEAL1020.json')['plants']if p['role']in failed]
    results=[]
    for arm,label in [(1,'LDS'),(2,'ANNEAL')]:
        for item in cases:
            p=read(G/'packets'/(item['tag']+'.json'))
            s,hs=call('S_'+label+'_'+item['tag'],p['A'],p['ciphertext'],p['exact_crib151'],C0,p['role'],kind='language',e=0,orth=False,cap=300,limit=1,arm=arm)
            hh=summarize(hs,p,'language')
            results.append(dict(tag=item['tag'],role=p['role'],A=p['A'],arm=arm,label=label,summary=s,selected=hh[0]if hh else None))
    write(G/'secondary_results_sealed.json',results)
    write(R/'SECONDARY_OUTPUT_SEAL1020.json',dict(positive_outputs_sha256=sha(G/'secondary_results_sealed.json'),outputs=[dict(tag=r['summary']['tag'],sha256=r['summary']['output_sha256'])for r in results],before_secondary_answer_comparison=True,primary_already_graded=True,method_unchanged_since_preplant_freeze=True))
    grades=[]
    for z in results:
        truth=read(G/'answers'/(z['tag']+'.json'));grades.append(dict(tag=z['tag'],role=z['role'],A=z['A'],arm=z['arm'],label=z['label'],grade=grade(z['selected'],truth),summary=z['summary']))
    negatives=[]
    for arm,label in [(1,'LDS'),(2,'ANNEAL')]:
        for role in failed:
            count=sum(z['grade']['passes']for z in grades if z['role']==role and z['arm']==arm)
            if count<2:continue
            for item in [p for p in cases if p['role']==role]:
                p=read(G/'packets'/(item['tag']+'.json'));cc=[(c+1)%83 for c in C0]
                s,hs=call('S_'+label+'_'+item['tag']+'_wrongc0',p['A'],p['ciphertext'],p['exact_crib151'],cc,role,kind='language',e=0,orth=False,cap=60,limit=1,arm=arm)
                negatives.append(dict(role=role,arm=arm,label=label,tag=item['tag']+'_wrongc0',summary=s))
            for i in range(4):
                tag=role+f'_null{i}';p=read(G/'packets'/(tag+'.json'))
                s,hs=call('S_'+label+'_'+tag,p['A'],p['ciphertext'],p['exact_crib151'],C0,role,kind='language',e=0,orth=False,cap=60,limit=1,arm=arm)
                negatives.append(dict(role=role,arm=arm,label=label,tag=tag,summary=s))
    cells=[]
    for arm,label in [(1,'LDS'),(2,'ANNEAL')]:
        for role in failed:
            gg=[z for z in grades if z['role']==role and z['arm']==arm];ns=[z['summary']for z in negatives if z['role']==role and z['arm']==arm]
            cells.append(dict(role=role,label=label,successes=sum(g['grade']['passes']for g in gg),called=len(gg),exact=sum(g['grade'].get('exact',False)for g in gg),caps=sum(g['summary']['status']=='UNKNOWN'for g in gg),negative_calls=len(ns),negative_keys=sum(s['hits1020']for s in ns),negative_caps=sum(s['status']=='UNKNOWN'for s in ns),pass_pilot=sum(g['grade']['passes']for g in gg)>=2 and len(ns)==len(gg)+4 and all(s['status']=='EMPTY'for s in ns)))
    write(R/'SECONDARY1020.json',dict(cells=cells,positives=grades,negatives=negatives,source_scope='Same frozen pilot plants; primary answers graded before this companion, with no post-answer solver/model changes. No gate credit transferred; a fresh gate would still be mandatory.'))
    checkpoint('stage2_secondary_checkpoint',cells=cells)
if __name__=='__main__':main()
