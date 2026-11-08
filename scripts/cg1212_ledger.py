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
    dump('LEDGER_FOLD1212.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),origin=subprocess.check_output(['git','rev-parse','origin/main']).decode().strip(),rows=fold,byte_for_byte=True))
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
    (ROOT/'data/research-map.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    subprocess.run(['/Users/vycdev/eyeloop/venv/bin/python','scripts/build_research_map.py'],check=True)
    subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    subprocess.run(['git','add','-A','--','notes/IDEAS.md','notes/pending','data/research-map.json','research-map.html'],check=True) if (ROOT/'notes/pending').exists() else subprocess.run(['git','add','-u','--','notes/IDEAS.md','data/research-map.json','research-map.html'],check=True)
if __name__=='__main__':main()
