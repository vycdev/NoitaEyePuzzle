"""Unchanged1019 Eye-parent null builder; no parent census or scoring here."""
from ac1066_common import *
LENGTHS=L;PG=G;FAMILIES={'947':('a27_eye947_null759.cpp','a27_eye947_detect759.cpp'),'942':('a30_speed942_null759.cpp','a30_speed942_detect759.cpp')}
# AST-load original builder functions without importing its side-effectful common.
names={n.name for n in ast.parse((ROOT/'scripts/hy1019_eye_nulls.py').read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name!='run'}
definitions(ROOT/'scripts/hy1019_eye_nulls.py',names,globals())
def build(stage,a,seeds):
 clock(stage+'_null_builder_before',A=a);parent=read(read(R/'PINS1066.json')['eye_packet_hash_only']['path'])['ciphertext'];family='947'if a==27 else'942'
 lib=G/('null_'+family+'.dylib')
 if not lib.exists():subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',*[str(ROOT/'scripts'/v)for v in FAMILIES[family]],'-o',str(lib)],check=True)
 hits=independent_blocks(parent);assert native_blocks(parent,family)==hits
 rows=[]
 for i,seed in enumerate(seeds):
  null,cert=generate(parent,seed,family,hits);assert cert['label']=='NULL_CERTIFIED';dest=G/f'{stage}_A{a}_null{i}.json';assert not dest.exists();write(dest,dict(ct=null,a=a,n=83,certificate=cert));rows.append(dict(index=i,seed=seed,packet=pin(dest),changed=cert['changed_positions'],changed_free=cert['changed_free']))
 write(R/f'{stage.upper()}_NULL_INPUT_SEAL1066_A{a}.json',dict(stage=stage,A=a,nulls=rows,builder=pin(ROOT/'scripts/hy1019_eye_nulls.py'),library=pin(lib),parent_access='Builder only, for preservation masks and certificates; no parent legality census, fit or naming.',all_certified=True))
 clock(stage+'_null_builder_complete',A=a,count=len(rows));return rows
if __name__=='__main__':
 a=int(sys.argv[2]);stage=sys.argv[1];seeds=[1066200000,1066200001]if stage=='price'else read(R/('FREEZE1066.json'if a==27 else'FREEZE_A30_1066.json'))['null_seeds'];build(stage,a,seeds)
