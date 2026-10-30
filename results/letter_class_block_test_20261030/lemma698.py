from common698 import *
from design698 import prototype
from physical646 import verify_original
import itertools, random
clock('stage1_lemma_before')
arms=['DICE24','DP24','HARP83','DUET83','LOCK18'];rows=[];calls=chars=0
for arm in arms:
    for N in (7,8,9):
        k=prototype(arm,2,toyN=N,replica=698000001);k['D']=list(reversed(range(N)))
        cls={k['D'][g['offset']+p]:j for j,g in enumerate(k['voices']) for p in range(g['n'])}
        for initial in itertools.product(*(range(g['n']) for g in k['voices'])):
            for n in range(7):
                for word in itertools.product(range(2),repeat=n):
                    s=list(initial);out=[]
                    for a in word:
                        j=k['route'][a];g=k['voices'][j];c=k['D'][g['offset']+g['mul'][s[j]][k['read'][a]]]
                        assert cls[c]==j;out.append(c)
                        s=[g['mul'][x][h] for g,x,h in zip(k['voices'],s,k['steps'][a])]
                    # Independent deck pull representation, including decoder.
                    deck=[k['D'][g['offset']+p] for g,z in zip(k['voices'],initial) for p in g['mul'][z]]
                    for a,c in zip(word,out):
                        bank=[deck[x] for x in k['read_global']];assert bank[a]==c and bank.index(c)==a
                        deck=[deck[x] for x in k['actions'][a]]
                    calls+=1;chars+=n
protos={};jobs=[]
for a,arm in enumerate(arms):
    for language,A,book in [('en',27,0),('fi',30,3)]:
        tag=f'{arm}_{A}';k=prototype(arm,A,replica=698000010+a);protos[tag]=k
        # Every possible local state and letter, all full-size voices.
        for letter,j in enumerate(k['route']):
            g=k['voices'][j]
            assert all(g['offset']<=g['offset']+g['mul'][z][k['read'][letter]]<g['offset']+g['n'] for z in range(g['n']))
        trial=698000100+len(jobs);trial+= (book-trial)%9
        jobs.append(dict(stage='lemma',trial=trial,source_trial=trial,language=language,id=arm,prototype=tag,block=len(jobs)))
save(G/'lemma_prototypes.json',protos);save(G/'lemma_jobs.json',jobs)
os.environ['RESEARCH_DEADLINE']=str(DEADLINE-1200)
node(P/'worker698.cjs',G/'lemma_jobs.json',G/'lemma_prototypes.json',G/'lemma.jsonl')
for line in (G/'lemma.jsonl').read_text().splitlines():
    q=json.loads(line);k=q['key'];cls=[-1]*83
    for j,g in enumerate(k['voices']):
        for p in range(g['n']):cls[k['D'][g['offset']+p]]=j
    assert all(cls[c]==k['route'][a] for p,s in zip(q['pt'],q['S']) for a,c in zip(p,s))
    physical=verify_original(q)
    rows.append(dict(id=q['id'],language=q['language'],sizes=[g['n'] for g in k['voices']],characters=physical,output_sha256=digest(q['S'])))
save(P/'LEMMA.json',dict(status='PROVED',toy_word_initial_state_cases=calls,toy_characters=chars,toy_scope='all binary words length 0..6; every initial tuple; two cyclic voices at N7,8,9 for each arm; arbitrary D handled by proof',full_size=rows))
clock('stage1_checkpoint')
