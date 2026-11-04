"""Two fresh unknown-key synthetic plants among each available literal menu."""
from kt1000_common import *
from kt1000_menu import normalize
from kt1000_plants import menu_plant
from kt1000_search import call,hits
from kt1000_physical import replay

def main():
    clock('stage1_power_before');m=read(R/'MENU1000.json');jobs=[];seals=[]
    for j,arm in enumerate(m['arms']):
        A=arm['A'];lang=arm['language'];menu=read(G/f'menu_{lang}_{A}.json')
        if not menu['real']:continue
        source=normalize((ROOT/'data/reference_texts/kalevala_english_pg5186.txt').read_text(),A)
        for i,hidden in enumerate([0,len(menu['real'])-1]):
            seed=1000100000+100*j+i;ans,ct=menu_plant(menu['real'][hidden],source,A,seed)
            ap=G/'answers'/f'power_{lang}_{A}_{i}.json';ip=G/'inputs'/f'power_{lang}_{A}_{i}.json'
            ans['hidden']=hidden;write(ap,ans);write(ip,dict(ciphertext=ct,arm=arm['arm'],plant=i))
            seals.append(dict(input=str(ip.relative_to(ROOT)),input_sha256=sha(ip),answer_sha256=sha(ap),seed=seed,plaintext_copy_pairs=18,ciphertext_forks=36))
            for kind in ['real','decoy']:
                for k,e in enumerate(menu[kind]):
                    jobs.append(dict(name=f'POWER_{lang}_{A}_{i}_{kind}_{k:04d}',A=A,model='M61_A4',ct=ct,crib=[[ALPH[A].index(c)for c in s]for s in e['prefixes']],kind=kind,index=k,plant=i,arm=arm['arm']))
    write(R/'POWER_INPUT_SEAL1000.json',dict(plants=seals,planned_calls=len(jobs),before_solver=True,procedural_separation='Same executor; files sealed before solving and output sealed before evaluator access, not OS blindness.'))
    rows=[]
    for p in jobs:
        if elapsed()+61>=3600:
            break
        s=call(**{k:p[k]for k in ['name','model','ct','crib','A']})
        rows.append(dict(**{k:p[k]for k in ['kind','index','plant','arm']},**s))
        if len(rows)%100==0:clock('stage1_power_progress',completed=len(rows),planned=len(jobs))
    write(G/'POWER_CALLS1000.json',rows)
    write(R/'POWER_OUTPUT_SEAL1000.json',dict(calls=len(rows),planned=len(jobs),inventory_sha256=sha(G/'POWER_CALLS1000.json'),outputs_digest=digest({s['name']:s['output_sha256']for s in rows}),before_grade=True))
    grades=[]
    for arm in m['arms']:
        A=arm['A'];lang=arm['language'];menu=read(G/f'menu_{lang}_{A}.json')
        if not menu['real']:continue
        for i in range(2):
            ans=read(G/'answers'/f'power_{lang}_{A}_{i}.json');ct=read(G/'inputs'/f'power_{lang}_{A}_{i}.json')['ciphertext']
            rr=[s for s in rows if s['arm']==arm['arm']and s['plant']==i];right=next((s for s in rr if s['kind']=='real'and s['index']==ans['hidden']),None)
            hh=hits(right['name'])if right else[]
            for h in hh:replay('M61_A4',h['w'],h['q'],h['text'],ct,A)
            correct=[sum(a==b for x,y in zip(h['text'],ans['text'])for a,b in zip(x,y))for h in hh]
            decoys=[s for s in rr if s['kind']=='decoy']
            grades.append(dict(arm=arm['arm'],plant=i,hidden=ans['hidden'],calls=len(rr),right_status=right['status']if right else'NOT_RUN',planted_entry_found=bool(hh),correct=correct,decoy_calls=len(decoys),decoy_keys=sum(s['hits']for s in decoys),caps=sum(not s['exhaustive']for s in rr),all_keys=sum(s['hits']for s in rr),seconds=sum(s['wall_seconds']for s in rr),completed=len(rr)==len(menu['real'])+len(menu['decoy']),matched_decoy_requirement_met=len(decoys)==arm['required_decoys']))
    write(R/'POWER1000.json',dict(rows=grades,total_calls=len(rows),planned_calls=len(jobs),caps=sum(not s['exhaustive']for s in rows),witnesses=sum(s['hits']for s in rows),search_seconds=sum(s['seconds']for s in rows),wall_seconds=sum(s['wall_seconds']for s in rows),consumer_power=all(g['planted_entry_found']and g['completed']for g in grades),matched_control_power=all(g['matched_decoy_requirement_met']for g in grades),owner_gate_credit=False,eye_access=False))
    clock('stage1_power_checkpoint',calls=len(rows),witnesses=sum(s['hits']for s in rows))
if __name__=='__main__':main()
