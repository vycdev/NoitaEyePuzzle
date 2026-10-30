"""Lane1 delivery-time fold; prohibited step paths remain unopened."""
import importlib.util,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('step483',ROOT/'scripts/w1_e2_coset_global_completion_20261030.py')
s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
def main():
    s.clock('delivery rebase before permitted pending fold')
    path=s.OUT/'DELIVERY_REBASE.json'
    receipt=json.loads(path.read_text()) if path.exists() else {'folded':[],'skipped_prohibited_running_paths':[]}
    ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();added=[];skip=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        if any('step'+str(n)+'_' in p.name for n in (482,475,469,471,473)):
            skip.append(p.name);continue
        body=p.read_text();sha=s.sha(p)
        text+=f'\n\n<!-- step483 delivery fold sha256:{sha} path:notes/pending/{p.name} -->\n\n## Step483 received administrative handoff: {p.name}\n\n'+body
        row={'path':str(p.relative_to(ROOT)),'sha256':sha,'bytes':p.stat().st_size}
        receipt['folded'].append(row);added.append(row);p.unlink()
    ledger.write_text(text)
    receipt['skipped_prohibited_running_paths']=skip
    receipt['reason']='Explicit prohibited running-step paths override general pending-fold housekeeping; no contents/hashes of skipped files read.'
    receipt['upstream']=subprocess.check_output(['git','rev-parse','origin/main'],cwd=ROOT,text=True).strip()
    s.save('DELIVERY_REBASE.json',receipt)
    checks_path=s.OUT/'DELIVERY_CHECKS.json'
    checks=json.loads(checks_path.read_text())
    checks['delivery_handoffs_folded']=len(receipt['folded']);checks['pending_prohibited']=skip
    s.save('DELIVERY_CHECKS.json',checks)
    data_path=ROOT/'data/research-map.json';data=json.loads(data_path.read_text())
    root=next(n for n in data['nodes'] if n['parent'] is None)
    evidence={'path':'results/w1_e2_coset_global_completion_20261030/DELIVERY_REBASE.json','label':'Step483 lane1 delivery handoffs; source hashes and prohibited-path skips'}
    if evidence not in root['evidence']:root['evidence'].append(evidence)
    data_path.write_text(json.dumps(data,indent=2,ensure_ascii=True)+'\n')
    note=ROOT/'notes/W1_E2_COSET_GLOBAL_COMPLETION_20261030.md';text=note.read_text()
    marker='\nDelivery rebase administration:'
    if marker in text:
        text=text[:text.index(marker)]+ '\n\nNEXT: Develop an exact GEN solver that packs cycle components, and validate it before a fresh power pilot.\n'
    ending='NEXT: Develop an exact GEN solver that packs cycle components, and validate it before a fresh power pilot.'
    detail=f"Delivery rebase administration: **{len(receipt['folded'])}** incoming permitted handoffs were folded verbatim into IDEAS with SHA-256 receipts. Explicitly prohibited pending files469/471/473/475/482 remain unopened and untouched. This is administrative only and changes no step483 result. [Receipt](../results/w1_e2_coset_global_completion_20261030/DELIVERY_REBASE.json).\n\n"
    text=text.replace(ending,detail+ending);note.write_text(text)
    s.clock('delivery pending fold checkpoint')
    print(json.dumps({'new_folded':len(added),'total_folded':len(receipt['folded']),'skipped':skip}))
if __name__=='__main__':main()
