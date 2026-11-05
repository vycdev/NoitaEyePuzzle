"""Mechanical1056 runner adaptation to the gated1002 exact puzzle consumer."""
from m69r1059_audit import *
import ast

def build():
 source=ROOT/'scripts/jq1056_runner.py';controls=read(ROOT/'results/jobqueue_1056_20261105/RUNNER_CONTROLS1056.json');assert sha(source)==controls['runner_sha256'];assert sha(ROOT/'scripts/lj1050_canonical.py')==controls['canonicalizer_sha256'];original=source.read_text();s=original
 replacements={
 "R = ROOT/'results/jobqueue_1056_20261105'":"R = ROOT/'results/m69run_1059_20261105'",
 "OLD = ROOT/'results/jobqueue_1056_20261105/generated/package1021'":"OLD = R/'generated/tail_package'",
 "BASE = ROOT/'results/jobqueue_1056_20261105/generated/production'":"BASE = R/'generated/tail_production'/os.environ.get('M69R1059_PHASE','parent')/os.environ.get('M69R1059_SHARD','0')",
 "args = [83, A, 9, A, 60, 1, 0, 0, -1, 1, 1]":"args = [83, A, 9, A, 60, 1000, 0, 0, -1]",
 'import jq1056_admission as hook':'import m69r1059_tail_admission as hook',
 "R/'PACKAGE1056.json'":"R/'TAIL_PACKAGE1059.json'",
 "R/'HISTORICAL_NULLS1056.json'":"R/'TAIL_NULL_PLAN1059.json'",
 'PREFLIGHT_PASS:3562 frozen pending calls':'PREFLIGHT_PASS:1059 exact frozen tail shard; no engine executed',
 'step1056 production':'step1059 production',
 }
 for a,b in replacements.items():assert a in s,a;s=s.replace(a,b)
 funcs={'parse_packet':"def parse_packet(raw):\n    return hook.validate_packet(raw,27)\n",'check_witness':"def check_witness(h,p,physical):\n    return hook.check_witness(h,p,physical)\n"}
 lines=s.splitlines(True)
 for n in sorted([n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)and n.name in funcs],key=lambda n:n.lineno,reverse=True):lines[n.lineno-1:n.end_lineno]=[funcs[n.name]]
 s=''.join(lines);dest=ROOT/'scripts/m69r1059_tail_runner.py';dest.write_text(s)
 patch=''.join(difflib.unified_diff(original.splitlines(True),s.splitlines(True),fromfile=str(source.relative_to(ROOT)),tofile=str(dest.relative_to(ROOT))))
 (R/'TAIL_RUNNER_DIFF1059.patch').write_text(patch)
 def sections(txt):
  ls=txt.splitlines(True);return{n.name:''.join(ls[n.lineno-1:n.end_lineno])for n in ast.parse(txt).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 a,b=sections(original),sections(s);oldclass=a['Runner']
 for x,y in replacements.items():oldclass=oldclass.replace(x,y)
 assert oldclass==b['Runner']
 write(R/'TAIL_RUNNER_DIFF1059.json',dict(status='PASS',source_sha256=sha(source),runner_sha256=sha(dest),diff_sha256=sha(R/'TAIL_RUNNER_DIFF1059.patch'),runner_class_storage_only=True,changed_sections=[k for k in a if a[k]!=b[k]],mechanical_changes=['Storage and admission hook','Exact1002 nine-token header, limit1000; no e/orth tokens','Exact1002 physical witness checker replaces tolerant BLK4 checker','Shards/phases selected outside unchanged Runner class'],numerical_engine_unchanged=True))
if __name__=='__main__':build()
