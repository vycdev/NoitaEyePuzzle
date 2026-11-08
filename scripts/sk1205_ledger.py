"""Lane1 byte-exact handoff folding and own research map entry."""
from sk1205_common import *

def fold():
 ledger=ROOT/'notes/IDEAS.md';rows=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=p.read_bytes();old=pin(p);present=raw in ledger.read_bytes()
  if not present:
   with ledger.open('ab')as f:f.write(b'\n\n'+raw)
  rows.append(dict(source=old,already_present=present,byte_exact=True));p.unlink()
 return rows

def update(final=False):
 clock('ledger_update',final=final);rows=fold();write(R/('LEDGER_FINAL_FOLD1205.json'if final else'LEDGER_FOLD1205.json'),dict(rows=rows,origin_revision=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()))
 p=ROOT/'notes/IDEAS.md';s=p.read_text();block='''<!-- BEGIN_DAILY_STEP1205 -->
## Daily summary — November 8, 2026, step 1205

We built a puzzle clue that links repeated text positions without naming any letters.
The clue held in all two hundred practice packets, and the searches passed complete checks on small puzzles for all three rules.
The common opening already follows from two of those rules, so only the extra copied text and rejoin assumptions add a new clue there.
The full practice searches are measuring whether that extra structure helps recover hidden text within the fixed time allowance.
No readable Eye text has appeared, and a fresh recovery test must pass before this method can be used on the real messages.
<!-- END_DAILY_STEP1205 -->

'''
 if '<!-- BEGIN_DAILY_STEP1205 -->'in s:s=re.sub(r'<!-- BEGIN_DAILY_STEP1205 -->.*?<!-- END_DAILY_STEP1205 -->\n*',lambda _:block,s,flags=re.S)
 else:s=block+s
 if '<!-- BEGIN_ROWS_STEP1205 -->'not in s:
  info=read(R/'SKELETON1205.json')['information'];bits={v['host']:v['nonimplied_nominal_bits']for v in info if v['level']=='S2'}
  s+='\n\n<!-- BEGIN_ROWS_STEP1205 -->\n|Step|Tier|Hypothesis|Test|Result|Numbers|Receipt|\n|---|---|---|---|---|---|---|\n'
  s+=f'|1205 SKELR structure|1|Letter-free equal-plaintext form ties add a useful middle crib rung|Public-fact implication proof; 200 fresh segmented-source plants; 200 structural nulls|CONTROLS PASS; form hypothesis only|S1/S2 200/200; wrong shifts 0/200; S2 nominal non-implied bits M1-6 {bits["M1-6"]:.6f}, CARRY {bits["CARRY"]:.6f}, A30 {bits["A30"]:.6f}; not conditional entropy|notes/SKELR_20261108.md; results/skelr_1205_20261108/SKELETON1205.json|\n'
  s+='|1205 SKELR engine|1|Pinned OLD and HOSTVAR exact search can enforce form ties|Complete R/brute versus SK/filtered keysets, supplied keys, shifted faults, symmetry|CONTROLS PASS|36 reduced puzzles,18 cross49;3x1027 exact;6 wrong-skeleton faults UNSAT; reflection preserves all ties|notes/SKELR_20261108.md; results/skelr_1205_20261108/CONTROLS1205.json|\n<!-- END_ROWS_STEP1205 -->\n'
 p.write_text(s)
 path=ROOT/'data/research-map.json';data=read(path);nodes=data['nodes'];ids={n['id']for n in nodes};parent='stateful'
 if 'skelr-1205'not in ids:nodes.append(dict(id='skelr-1205',parent=parent,kind='method',status='inconclusive',title='Letter-free form ties for M1 puzzle clocks',rule='Frozen S1 opening equalities; S2 adds E1/W1 rejoin and literal copied-core hypotheses. M1-6 OLD, CARRY, A30 unchanged.',observed='All200 fresh source packets satisfy both skeletons; all36 reduced controls agree with brute force; supplied-key and shifted-skeleton faults pass.',limits='Equality skeleton is a source-form assumption. Openings are redundant on reset hosts. Nominal letter bits are not independent ciphertext evidence. Unknown-key power, gate and Eye remain separate.',next='Measure frozen R versus SK power on synthetic packets before admitting any owner gate.',description='Step1205 tests a middle rung between ciphertext alone and literal opening letters, using only already committed public structure.',entryCondition='Public-fact freeze, exact reduced keysets, supplied-key replay and reflection audit pass.',revisitWhen='A frozen SK power pilot or a new independently validated propagation method supplies additional evidence.',evidence=[dict(path='notes/SKELR_20261108.md',label='SKELR report'),dict(path='results/skelr_1205_20261108/CONTROLS1205.json',label='Exact controls')]))
 path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 # Keep the existing historical host scopes visible during the active run.
 rp=ROOT/'README.md';rs=rp.read_text()
 if '[SKELR]'not in rs:rs=rs.replace('[HOSTVAR](notes/HOSTVAR_20261108.md)','[SKELR](notes/SKELR_20261108.md) · [HOSTVAR](notes/HOSTVAR_20261108.md)')
 rp.write_text(rs)
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);subprocess.run(['git','add','data/research-map.json','research-map.html'],check=True)
 clock('ledger_checks_complete');checkpoint('byte-exact pending fold SKELR ledger and research map checks')
if __name__=='__main__':update('--final'in sys.argv)
