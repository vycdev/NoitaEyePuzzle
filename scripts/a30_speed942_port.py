"""Copy future runtime pieces into owned paths; preserve old scientific settings."""
from a30_speed942_common import *
import ast

def port():
 for stem in ['builder.py','counter.cpp','jobcollect.py','longjob.py','eye.py','eyenulls.py','null759.cpp','detect759.cpp','resume_test.py']:
  s=(ROOT/f'scripts/a30_legal4_939_{stem}').read_text().replace('a30_legal4_939','a30_speed942')
  if stem=='builder.py':
   # Keep only Counter, deterministic framing helpers and public source loader.
   cut=s.find('def plants(')
   if cut>=0:s=s[:cut]
  if stem=='longjob.py':
   s=s.replace("import a30_speed942_run as gen","import a30_speed942_generator as gen").replace("gen.null(q['ciphertext'],case['seed'])","gen.null(q['ciphertext'],case['seed'],rule)")
   s=s.replace("for book in read(R/'GATE_BOOKS.json'):","for book in read(R/'GATE_BOOKS.json'):\n  if str(book['book'])not in cfg['book_hashes']:continue")
  if stem=='eye.py':
   s=s.replace('SEEDS=[939904759,939904760,939904761,939904762]',"SEEDS={r:([936904759,936904760,936904761,936904762]if r in ('B2','H3')else[939904759,939904760,939904761,939904762])for r in RULES}")
   s=s.replace('for seed in SEEDS:','for seed in SEEDS[rule]:').replace("R/'EYE_RUN_A30_LEGAL4.md'","R/f'EYE_RUN_A30_LEGAL_{rule}_R2.md'")
  if stem=='resume_test.py':
   s=s.replace('939990000','942990000').replace("if read(R/'PILOT.json')['labels'][rule]!='LEGAL_GATE_READY':continue","if read(R/'ENGINE_EQUIVALENCE.json')['rules'][rule]['label']!='PASS':continue")
  (ROOT/f'scripts/a30_speed942_{stem}').write_text(s)
 s=(ROOT/'scripts/a30_speed942_common.py').read_text().replace("WRONG={'T1':'H2','H2':'B3','B3':'L1','L1':'B2'}","WRONG={'T1':'H2','H2':'B3','B3':'L1','L1':'B2','B2':'L1','H3':'T1'}")
 (ROOT/'scripts/a30_speed942_common.py').write_text(s)
 # Preserve BOTH historical structural-null trial schedules exactly.
 gen='''"""Owned frozen framing; no cohort generation at import, no command entrypoint."""\nfrom a30_speed942_native import *\nfrom a30_speed942_reference import expand\nfrom a30_speed942_physical import rebuild_key\nfrom a30_speed942_builder import Counter,partition,project,source,covered,mapmetrics\n'''
 for prefix,names in [('a30_legal4_939',['framed','null','wrongframed','geometry']),('a30_legal_gate936',['null'])]:
  text=(ROOT/f'scripts/{prefix}_run.py').read_text();tree=ast.parse(text)
  for name in names:
   node=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name);code=ast.get_source_segment(text,node)
   if name=='null':code=code.replace('def null(',f'def null{936 if prefix.endswith("936")else 939}(',1)
   gen+='\n'+code+'\n'
 gen+='\ndef null(ct,seed,rule):return (null936 if rule in ("B2","H3")else null939)(ct,seed)\n'
 (ROOT/'scripts/a30_speed942_generator.py').write_text(gen)
 books=[]
 for old in [OLD936,OLD939]:books+=read(old/'GATE_BOOKS.json')
 write(R/'GATE_BOOKS.json',books)
 for rule in RULES:
  old=oldroot(rule);(R/f'GATE_CONFIG_{rule}.json').write_bytes((old/f'GATE_CONFIG_{rule}.json').read_bytes())
 for old,names in [(OLD936,['LEGAL.md']),(OLD939,['LEGAL4.md','MAP_COORDINATES.json','SOURCE_PREFLIGHT_ADDENDUM.md','SPEED_AND_PILOT_ADDENDUM.md'])]:
  for name in names:(R/name).write_bytes((old/name).read_bytes())
 write(R/'RUNTIME_PORT.json',dict(generator_function_identity='AST identity for framed/geometry; both historical null seed schedules retained; WRONG union retains both mappings',gate_configs_byte_identical={r:sha(R/f'GATE_CONFIG_{r}.json')==sha(oldroot(r)/f'GATE_CONFIG_{r}.json')for r in RULES},gate_cases_generated=False))
if __name__=='__main__':port()
