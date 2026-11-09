"""Lane 1 ledger upkeep, reading only named public result metadata."""
import datetime, hashlib, json, pathlib, subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1]
R=ROOT/'results/carrygate_1212_20261108'
def dump(name,x): (R/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def main():
    subprocess.run(['git','fetch','origin'],check=True)
    pending=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','notes/pending/']).decode().splitlines()
    p=ROOT/'notes/IDEAS.md';body=p.read_bytes();fold=[]
    for name in pending:
        if not name.endswith('_IDEAS_ROWS.md'):continue
        raw=subprocess.check_output(['git','show','origin/main:'+name])
        if raw not in body:body+=b'\n\n'+raw
        assert raw in body
        local=ROOT/name
        if local.exists():
            assert local.read_bytes()==raw
            local.unlink()
        fold.append(dict(path=name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),present_byte_for_byte=True))
    p.write_bytes(body)
    previous=json.loads((R/'LEDGER_FOLD1212.json').read_text())if (R/'LEDGER_FOLD1212.json').exists()else{}
    history=previous.get('history',[])
    if previous and 'history'not in previous:history=[previous]
    history.append(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),origin=subprocess.check_output(['git','rev-parse','origin/main']).decode().strip(),rows=fold,byte_for_byte=True))
    dump('LEDGER_FOLD1212.json',dict(history=history,rows=[r for h in history for r in h['rows']],byte_for_byte=True))
    src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-m1family_1200/results/m1family_1200/generated/RESULT.json')
    raw=src.read_bytes();res=json.loads(raw);rows=[]
    data=json.loads((ROOT/'data/research-map.json').read_text())
    caveat='Scoped to the exact AF/PROUHET13 host and framing; parents UNSAT too, little Eye-specific contrast. These are linked finite-menu results, not independent cipher SIGNAL or a broader family exclusion.'
    for design in ('LETTER049','EDGE49_10','MIRROR9','KEYROW12'):
        x=res['designs'][design];e=x['Eye']['rows'];g=x['gate']
        rows.append(dict(design=design,gate_status=g['status'],plant_successes=g['plant_successes'],correct=[v['correct']for v in g['plant_grades']],Eye=e[0],parents=e[1:]))
        node=dict(id='m1family-1200-'+design.lower().replace('_','-'),parent='stateful',kind='test',status='excluded',title=design+' on AF/PROUHET13',rule=design+' exact frozen m1family1200 model on A27 AF/PROUHET13 host; one ciphertext-only R call after its own owner gate.',observed=f"Gate {g['status']} {g['plant_successes']}/4; Eye UNSAT in {e[0]['seconds']:.3f}s; all four parents UNSAT. KEYROW12 is marginal3/4." if design=='KEYROW12' else f"Gate {g['status']} {g['plant_successes']}/4; Eye UNSAT in {e[0]['seconds']:.3f}s; all four parents UNSAT.",limits=caveat,next='Preserve this scope; use independently powered host changes for new tests.',description='Collected completed long-job metadata; scalar gate replay is recorded in M1RED1210.',entryCondition='Own frozen gate passed; one actual-input call.',revisitWhen='An independently verified legal key contradicts this exact verdict, or a new host passes its own gate.',evidence=[dict(path='notes/M1RED_20261108.md',label='Collected result and independent gate replay'),dict(path='results/carrygate_1212_20261108/LEDGER_PRIOR1212.json',label='Read-only RESULT metadata extraction')])
        data['nodes']=[n for n in data['nodes']if n['id']!=node['id']]+[node]
    dump('LEDGER_PRIOR1212.json',dict(source=str(src),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),rows=rows,caveat=caveat,read_only=True,Eye_bytes_read=False))
    for design in ('PFXWORD7','PFXCOUNT7'):
        node=dict(id='pfxsplit-1209-'+design.lower(),parent='stateful',kind='test',status='excluded',title=design+' on AF/PROUHET13',rule=design+' frozen seven-detent prefix clock on the exact A27 AF/PROUHET13 reset host.',observed='Fresh owner gate PASS4/4 exact plants; all4 gate nulls UNSAT. Eye and all4 structural parents UNSAT; all6,533,760 outer AF tuples rejected by the shared necessary suffix relaxation.',limits=caveat,next='Use the shared host-core audit to distinguish host rejection from clock information.',description='PFXSPLIT1209 sound necessary-domain propagation and exact search; gate PASS is conditional decoder power.',entryCondition='Fresh gate and pushed freeze precede one Eye call per design.',revisitWhen='An independently verified legal key contradicts this exact result or a new host passes its own gate.',evidence=[dict(path='notes/PFXSPLIT_20261108.md',label='PFXSPLIT gates and Eye/parent UNSATs')])
        data['nodes']=[n for n in data['nodes']if n['id']!=node['id']]+[node]
    if (R/'GATE1212.json').exists():
        g=json.loads((R/'GATE1212.json').read_text());eye=json.loads((R/'EYE1212.json').read_text())if (R/'EYE1212.json').exists()else{'status':'NOT_RUN'}
        correct=[v['correct']for v in g['grades']]
        daily=('We ran the frozen recovery check on four new practice message sets and four comparison samples.\n'
            f"The practice check {('passed'if g['status']=='PASS'else'failed')}, with correct-character counts of {', '.join(str(x)if x is not None else 'unresolved' for x in correct)} out of 1,027.\n"
            +('The real messages were rejected by this exact carry-between-messages rule, as were all completed comparison samples.\n'if eye['status']=='UNSAT'else'The real-message result remains '+eye['status'].lower().replace('_',' ')+' under the frozen rule.\n')
            +'No readable Eye text appeared.\n'
            +'The next task is to compare the independent host audit before changing the puzzle rule.\n')
        marker='<!-- BEGIN_DAILY_STEP1212 -->';end='<!-- END_DAILY_STEP1212 -->'
        text=p.read_bytes().decode('utf-8')
        if marker in text:text=text[:text.index(marker)]+text[text.index(end)+len(end):].lstrip('\n')
        text=marker+'\n## Daily summary — November 9, 2026, step 1212\n\n'+daily+end+'\n\n'+text
        marker='<!-- BEGIN_ROWS_STEP1212 -->';end='<!-- END_ROWS_STEP1212 -->'
        if marker in text:text=text[:text.index(marker)]+text[text.index(end)+len(end):]
        text+='\n\n'+marker+'\n|Step|Tier|Hypothesis|Test|Result|Evidence|\n|---|---|---|---|---|---|\n'
        text+=f"|1212 CARRYGATE|1|Frozen CARRY plus S2 can recover fresh puzzle text before one actual-input decode.|Four 1800s plants and four nulls; all8 sealed before grading; owner98% plus legal equivalence.|Gate {g['status']}; correct {correct}; Eye {eye['status']}; caps remain UNKNOWN.|[Report](CARRYGATE_20261108.md), [gate](../results/carrygate_1212_20261108/GATE1212.json).|\n"
        if (R/'TAIL1212.json').exists():
            t=json.loads((R/'TAIL1212.json').read_text());calls=t.get('A30',[])+t.get('M16',[])
            status=[v['output']['status']for v in calls]
            text+=f"|1212 synthetic tail|1|Fresh expanded-alphabet and six-state practice packets test search power separately from the frozen Eye verdict.|A30 S2/R on EN, FI and a structural null, then two M1-6 S2 plants; 1800s caps, fresh reserved books/seeds.|{t['status']}; call statuses {status}; no gate credit or Eye regrading.|[Tail](../results/carrygate_1212_20261108/TAIL1212.json).|\n"
        text+='|1212 prior-result map|1|Accurately scoped prior AF/PROUHET13 verdicts aid host comparison.|Read-only m1family1200 RESULT plus PFXSPLIT1209 note; no Eye bytes.|Four m1family and two prefix-clock Eye UNSAT entries; parents UNSAT too, little Eye-specific contrast.|[Receipt](../results/carrygate_1212_20261108/LEDGER_PRIOR1212.json).|\n'+end+'\n'
        p.write_bytes(text.encode('utf-8'))
        node=next(n for n in data['nodes']if n['id']=='skelr-1205')
        add=f" Step1212 frozen owner gate {g['status']}, correct {correct}; CARRY+S2 Eye {eye['status']}. Parent and ordered tail details in CARRYGATE. Complete UNSAT is scoped to CARRY+S2, not other hosts; capped searches remain UNKNOWN."
        if ' Step1212 'in node['observed']:node['observed']=node['observed'].split(' Step1212 ')[0]
        node['observed']+=add
        node['next']='Compare the independent host-core audit before proposing a distinctly specified new host.'
        node['evidence']=[v for v in node['evidence']if v['path']!='notes/CARRYGATE_20261108.md']+[dict(path='notes/CARRYGATE_20261108.md',label='Frozen CARRY owner gate and conditional Eye comparison')]
    (ROOT/'data/research-map.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    subprocess.run(['/Users/vycdev/eyeloop/venv/bin/python','scripts/build_research_map.py'],check=True)
    subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    subprocess.run(['git','add','-A','--','notes/IDEAS.md','notes/pending','data/research-map.json','research-map.html'],check=True) if (ROOT/'notes/pending').exists() else subprocess.run(['git','add','-u','--','notes/IDEAS.md','data/research-map.json','research-map.html'],check=True)
if __name__=='__main__':main()
