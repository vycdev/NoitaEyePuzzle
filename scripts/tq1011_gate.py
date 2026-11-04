"""Freeze and run at most one fresh owner puzzle gate per passing alphabet."""
import sys
sys.dont_write_bytecode = True
from tq1011_ladder import checkfreeze as ladderfreeze
from tq1011_campaign import *
from tq1011_certificate import certificate,passes
from tq1011_packet import witnesses

def truecrib(base,A,seed):
    _,edits = corrupt(base,A,1,seed)
    out = [b[:] for b in base];rng = random.Random(seed+77)
    for ed in edits:
        coords = ed['coordinates'];b,t = coords[0];old = base[b][t];allowed = []
        for a in range(A):
            if not cost(old,a,A,True):continue
            trial = [r[:] for r in out]
            for c,u in coords:trial[c][u] = a
            if all(n>=len(trial[i]) or n>=len(trial[j]) or trial[i][n]!=trial[j][n] for i,j,n in TREE):allowed.append(a)
        assert allowed;new = rng.choice(allowed)
        for c,u in coords:out[c][u] = new
        ed.update(old=old,new=new)
    assert all(sum(cost(a,b,A,True) for a,b in zip(x,y))==1 for x,y in zip(base,out))
    return out,edits

def freeze():
    clock('stage3_freeze_before');ladderfreeze()
    cells = [dict(A=c['A'],e=1,shape=188) for c in read(R/'LADDER1011.json')['cells'] if c['passed']]
    assert cells,'NO_PASSING_LADDER'
    assert not read(R/'FRESHNESS_CLOSE1011.json')['collisions']
    build = read(R/'BUILD1011.json');pins = read(R/'PINS1011.json')
    menu_pins = [p for p in pins['pins'] if any(t in p['path'] for t in ['MENU1002.json','MENU_INDEX980.json','menu_A27.json','MENUS980/A30_'])]
    f = dict(cells=cells,alphabet_order=[27,30],model='M61_A4',keyword_domain='full A*A;729 atA27,900 atA30',
        initial_deck='free bijective83-card naming',alphabets=ABC,framing='nine933reset bodies',lengths=L,
        shape=SHAPES[188],e=1,orthography=CLASSES,positional_only=True,
        orthography_sha256=sha(ROOT/'results/tolerant_crib_1001_20261104/ORTHOGRAPHY1001.md'),
        checker_sha256=sha(ROOT/'scripts/tq1011_certificate.py'),
        certificate='EXACT or construct hprime=M_beta_inverse M_a h from1008proof; all residuals must be precisely the9common leading letters; independent selected/planted/constructed physical replay',
        cap_seconds=60,witness_limit=10000,
        selection='lexicographic complete(keyword,naming) among all emitted witnesses across all21real-parent guesses per plant; no language score',
        positive_cap='Valid complete selected witness emitted within cap can pass; unexhausted enumeration reported and never used as uniqueness evidence',
        gate_plants=4,wrong_entries_per_plant=20,matched_nulls_per_plant=2,
        parent_calls_per_alphabet=252,negative_calls_per_alphabet=248,
        gate_rule='>=3of4selected texts at>=98percent with every residual certified and every body exactly reencrypted; ALL248wrong-entry/null calls exhaustive EMPTY; a capped negative or unrun call fails. No failed-gate retry.',
        gate_stage_deadline_seconds=10200,
        gate_source='last4disjoint reserved books/alphabet; menu-conditioned copied-block synthetic text; actual paid errors made BEFORE independent physical encryption; same unedited natural guess supplied',
        error_law='even plants1shared opening position0or1; odd plants1private position/body; every path exactly1paid error outside free orthography; fork inequalities preserved',
        seeds=dict(gate='1011300000+100A+i',source='gate+1000',key='gate+2000',errors='gate+5000',
                   nulls='1011400000+100A+4i+k',eye_nulls='1011900000+4j+i;j0A27,j1A30',eye_null_entries='1011910000+100j+i'),
        procedural_sealing='All gate outputs for an alphabet sealed before its answers are opened; same executor, not OS-enforced blindness',
        engine_sha256=build['engine_sha256'],binary_sha256=build['binary_sha256'],tables=build['tables'],
        source_sha256=sha(R/'SOURCES1011.json'),ladder_rule_sha256=sha(R/'LADDER_RULES1011.json'),
        menus=menu_pins,menu_counts={'27':dict(real=1000,D1=1000,D2=100),'30':dict(real=2000,decoy=200)},
        menu_order='A27real thenD1 thenD2; A30real then decoy; frozen entry order',
        eye_rule='Only a passing alphabet receives one tolerant e1menu run. First4certified904/759Eye-parent nulls,100seeded real entries each; all400must exhaust EMPTY. No fitting/tuning to Eye values. One published-value read authenticated to933hash.',
        eye_input='data/derived/messages.json; b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08; dropc0; east1,west1,east2,west2,east3,west3,east4,west4,east5',
        eye_arm_budget_seconds=1800,eye_budget='includes null construction and calls plus menu; refuse next60scall if full allowance unavailable; exact untouched/capped ranks in unsubmitted REQUEST_DRAFT_1011',
        eye_deadline_seconds=11700,task_budget='one serial worker;200machine minutes conservatively charge all elapsed;240awake minutes;300scloseout reserve',
        candidate_rule='Every returned key/corrected crib/paid position/equivalence class exported. Any real or decoy key pauses arm for full body review; readable text stops for Tier2. Resume only unstarted gated alphabet after explicit local nonreadable review. No Eye re-read/retry.',
        no_fit='Frozen model,menu,framing,orthography,e,caps unchanged on Eye values; synthetic diagnosis cannot tune the frozen run',
        scripts={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/f'scripts/tq1011_{m}.py' for m in
            ['common','models','source','search','nulls','campaign','packet','certificate','ladder','gate','eye']]})
    write(R/'GATE1011.json',f)
    write(R/'EYE_RUN1011.json',{k:f[k] for k in ['cells','model','keyword_domain','initial_deck','alphabets','framing','lengths','shape','e','orthography','orthography_sha256','checker_sha256','certificate','cap_seconds','witness_limit','selection','positive_cap','gate_rule','seeds','engine_sha256','binary_sha256','tables','menus','menu_counts','menu_order','eye_rule','eye_input','eye_arm_budget_seconds','eye_budget','eye_deadline_seconds','task_budget','candidate_rule','no_fit','scripts']})
    clock('stage3_freeze_checkpoint',cells=cells)

def checkfreeze():
    f = read(R/'GATE1011.json');p = read(R/'GATE_PUSHED1011.json')
    assert p['pushed'] and p['gate_sha256']==sha(R/'GATE1011.json') and p['eye_sha256']==sha(R/'EYE_RUN1011.json')
    assert sha(G/'engine')==f['binary_sha256'] and sha(ROOT/'scripts/jb1008_engine.cpp')==f['engine_sha256']
    assert sha(R/'SOURCES1011.json')==f['source_sha256']
    for path,h in f['scripts'].items():assert sha(ROOT/path)==h,path
    return f

def main():
    clock('stage3_gate_before');f = checkfreeze();src = read(R/'SOURCES1011.json');arms = []
    for cell in f['cells']:
        A = cell['A'];real,_ = menus(A);books = [b for b in src['books'] if b['A']==A][-4:]
        jobs,certs,answers = [],[],[]
        for i,book in enumerate(books):
            seed = 1011300000+100*A+i;rng = random.Random(seed);idx = rng.randrange(len(real))
            base = crib(real[idx],A);actual,edits = truecrib(base,A,seed+5000)
            ans,ct = make('M61_A4',A,book['book'],actual,seed+1000)
            ans.update(hidden_index=idx,edits=edits,true_crib=actual,base_crib=base)
            ap = G/'answers'/f'GATE_A{A}_{i}.json';write(ap,ans)
            answers.append(dict(path=str(ap.relative_to(ROOT)),sha256=sha(ap)))
            indices = sorted(rng.sample([j for j in range(len(real)) if j!=idx],20)+[idx])
            parents = [(f'p{i}',ct)]
            for k in range(2):
                nul,cert = null904(ct,1011400000+100*A+4*i+k,PAIRS);assert nul is not None,cert
                certs.append(dict(plant=i,null=k,**cert));parents.append((f'n{i}_{k}',nul))
            for tag,cipher in parents:
                for j in indices:jobs.append(dict(name=f'GATE_A{A}_{tag}_m{j:04d}',tag=tag,plant=i,index=j,ct=cipher,crib=crib(real[j],A)))
        write(G/f'GATE_A{A}_jobs.json',jobs)
        write(R/f'GATE_INPUT_SEAL1011_{A}.json',dict(answers=answers,
              jobs=[dict(name=j['name'],sha256=digest([j['ct'],j['crib']])) for j in jobs]))
        write(R/f'GATE_NULL_CERTIFICATES1011_{A}.json',certs);rows = []
        for j in jobs:
            if elapsed()+60>=f['gate_stage_deadline_seconds'] or elapsed()+60+300>=12000:break
            s,h = call(j['name'],A,j['ct'],j['crib'],e=1,orth=True,cap=60)
            rows.append(dict(tag=j['tag'],plant=j['plant'],index=j['index'],**s))
        seal(f'GATE_A{A}',rows);complete = len(rows)==len(jobs);grades=[];negall=[]
        for i in range(4):
            ans = read(G/'answers'/f'GATE_A{A}_{i}.json');hh=[]
            for s in rows:
                if s['tag']==f'p{i}':hh += [dict(call=s['name'],**h) for h in witnesses(G/'outputs'/(s['name']+'.jsonl'))]
            hh.sort(key=lambda h:(h['w'],h['q']))
            neg = [s for s in rows if s['plant']==i and(s['tag']!=f'p{i}' or s['index']!=ans['hidden_index'])]
            negall += neg
            cert = None
            if hh:
                cipher = next(j['ct'] for j in jobs if j['name']==hh[0]['call'])
                cert = certificate(hh[0],ans,cipher,A)
            grades.append(dict(plant=i,passed=bool(cert and passes(cert)),correct=cert['correct'] if cert else 0,
                exact=bool(cert and cert['status']=='EXACT'),certified_equivalent=bool(cert and cert['status']=='CERTIFIED_LEADING'),
                certificate=cert,selected_call=hh[0]['call'] if hh else None,positive_keys=len(hh),
                negative_calls=len(neg),negative_keys=sum(s['hits'] for s in neg),negative_caps=sum(not s['exhaustive'] for s in neg)))
        passing = complete and sum(g['passed'] for g in grades)>=3 and len(negall)==248 and all(s['status']=='EMPTY' and s['exhaustive'] for s in negall)
        arm = dict(A=A,passed=passing,complete=complete,calls=len(rows),remaining_calls=len(jobs)-len(rows),
            grades=grades,plant_passes=sum(g['passed'] for g in grades),exact=sum(g['exact'] for g in grades),
            certified_equivalent=sum(g['certified_equivalent'] for g in grades),
            negative_calls=len(negall),negative_empty=sum(s['status']=='EMPTY' for s in negall),
            negative_caps=sum(not s['exhaustive'] for s in negall),negative_keys=sum(s['hits'] for s in negall),
            total_keys=sum(s['hits'] for s in rows),all_rows_sha256=digest(rows))
        write(G/f'GATE_A{A}_rows.json',rows);arms.append(arm)
        write(R/'GATE_RESULT1011.json',dict(arms=arms,authorized=[a['A'] for a in arms if a['passed']]))
        clock('stage3_gate_alphabet_checkpoint',A=A,passed=passing,plants=arm['plant_passes'],
              negative_caps=arm['negative_caps'],negative_keys=arm['negative_keys'])
    clock('stage3_gate_checkpoint',authorized=[a['A'] for a in arms if a['passed']])

if __name__ == '__main__':
    if '--freeze' in sys.argv:freeze()
    else:main()
