"""Closing lane-one handoff reconciliation after a concurrent final close lands."""
from cs1122_close import *
def main():
    clock('stage5_closing_ledger_before')
    # Preserve the earlier final-fold receipt; bind this later snapshot separately.
    tree=ast.parse((ROOT/'scripts/cs1122_close.py').read_text());node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='fold_final');source=ast.unparse(node).replace('LEDGER_FOLD_FINAL1122.json','LEDGER_FOLD_CLOSING1122.json').replace('ledger_fold_final','ledger_fold_closing');ns=dict(globals());exec(compile(source,'closing_ledger_snapshot1122','exec'),ns);folds=ns['fold_final']()
    subprocess.run([sys.executable,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    manifest();v=read(R/'FINAL_VALIDATION1122.json');v['manifest']=pin(R/'GENERATED_MANIFEST1122.json');v['closing_ledger_fold']=pin(R/'LEDGER_FOLD_CLOSING1122.json');write(R/'FINAL_VALIDATION1122.json',v)
    clock('stage5_closing_ledger_complete',folded=[r['path'] for r in folds]);checkpoint('closing ledger reconcile committed handoff and refresh manifest map checks',extra=['notes/IDEAS.md','research-map.html',*[r['path'] for r in folds]])
if __name__=='__main__':main()
