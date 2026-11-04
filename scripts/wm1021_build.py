"""Owned sparse-crib adapters; preserve original physical search equations."""
from wm1021_common import *
import shutil
def main():
    clock('stage1_build_before')
    pins=read(R/'PINS1021.json')['pins'];rows=[]
    # The tolerant cost is positional. An unspecified location costs zero;
    # the exact-prefix fast path stops at its first unspecified position.
    src=(ROOT/'scripts/tol1001_engine.cpp').read_text()
    src=src.replace('int cost(int expected,int actual){return fault==3?0:classid(expected)!=classid(actual);}',
                    'int cost(int expected,int actual){return expected<0?0:(fault==3?0:classid(expected)!=classid(actual));}')
    src=src.replace('int y=ct[b][s.t[b]],p=s.d[b][readsite[a]];if(!bind',
                    'if(a<0)break;int y=ct[b][s.t[b]],p=s.d[b][readsite[a]];if(!bind')
    src=src.replace('if(crib[b][t]!=s.text[b][t])','if(crib[b][t]>=0&&crib[b][t]!=s.text[b][t])')
    (ROOT/'scripts/wm1021_tolerant.cpp').write_text(src)
    shutil.copyfile(ROOT/'scripts/rf1017_relation.cpp',ROOT/'scripts/wm1021_relation.cpp')
    src=(ROOT/'scripts/lg1013_engine.cpp').read_text()
    src=src.replace('struct Body { array<uint8_t,NN> deck{};',
         'int inverse_sites[9][150];bool mapped=false;\nstruct Body { array<int16_t,150> original{};array<bool,150> credited{};int which=0;array<uint8_t,NN> deck{};')
    old='void observe(Body&b,int a){b.score+=logp(b,a);b.context=(b.context*A+a)%powers[4];b.hlen=min(4,b.hlen+1);}'
    new='''void observe(Body&b,int a){
 if(!mapped){b.score+=logp(b,a);b.context=(b.context*A+a)%powers[4];b.hlen=min(4,b.hlen+1);return;}
 int j=inverse_sites[b.which][b.pos];b.original[j]=a;
 for(int q=j;q<=j+4&&q<150;q++){
  if(b.credited[q])continue;int lo=max(0,q-4),ix=0;bool ready=true;
  for(int k=lo;k<=q;k++){if(b.original[k]<0){ready=false;break;}ix=ix*A+b.original[k];}
  if(ready){int n=q-lo+1;b.score+=language.empty()?-log((double)A):language[offsets[n]+ix];b.credited[q]=true;}
 }
}'''
    assert old in src;src=src.replace(old,new)
    src=src.replace('if(t<(int)crib[b].size()){','if(t<(int)crib[b].size()&&crib[b][t]>=0){')
    src=src.replace('z.pos<(int)crib[b].size()&&aa!=crib[b][z.pos]',
                    'z.pos<(int)crib[b].size()&&crib[b][z.pos]>=0&&aa!=crib[b][z.pos]')
    src=src.replace('z.pos<(int)crib[b].size()&&a!=crib[b][z.pos]',
                    'z.pos<(int)crib[b].size()&&crib[b][z.pos]>=0&&a!=crib[b][z.pos]')
    src=src.replace('if(arm==3){if(argc!=4)', 'if(argc==5){ifstream m(argv[4]);for(int b=0;b<B;b++)for(int t=0;t<150;t++)m>>inverse_sites[b][t];if(!m)return 14;mapped=true;}\n if(arm==3){if(argc!=4)')
    src=src.replace('iota(initial.body[b].deck.begin(),initial.body[b].deck.begin()+N,0);',
                    'initial.body[b].which=b;initial.body[b].original.fill(-1);iota(initial.body[b].deck.begin(),initial.body[b].deck.begin()+N,0);')
    (ROOT/'scripts/wm1021_language.cpp').write_text(src)
    for name in ['tolerant','relation','language']:
        guard(30,deadline=3600)
        source=ROOT/f'scripts/wm1021_{name}.cpp';binary=G/name
        subprocess.run(['clang++','-O3','-std=c++17',str(source),'-o',str(binary)],check=True)
        rows.append(dict(name=name,source_sha256=sha(source),binary_sha256=sha(binary)))
    for name,role in [('baseline_tolerant','tolerant_binary'),('baseline_relation','relation_binary'),('baseline_language','language_binary')]:
        shutil.copy2(pins[role]['path'],G/name);(G/name).chmod(0o755)
    for A in [27,30]:shutil.copy2(pins[f'table_A{A}']['path'],G/f'tables/A{A}.actions')
    write(R/'BUILD1021.json',dict(programs=rows,
          tolerant_change='unknown crib positions cost0; prefix shortcut stops at first unknown; report paid differences only at specified positions',
          relation_change='byte-identical source copy; wrapper maps cribs and wire before invocation',
          language_change='sparse crib admissibility; add each original-order order<=5 log probability exactly once when all its original context positions are available; physical equations and exact finish unchanged',
          no_shared_code_modified=True))
    clock('stage1_build_checkpoint',binaries=3)
if __name__=='__main__':main()
