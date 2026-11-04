"""Create task-owned role adapters without changing historical puzzle engines."""
from fs1020_common import *

def main():
    checkpoint('stage1_build_before')
    src=(ROOT/'scripts/jb1008_engine.cpp').read_text()
    src=src.replace('vector<Interval> intervals;', 'int role1020=0,c01020[BB]{};\nvoid reset1020(uint8_t*d,int b){iota(d,d+N,0);if(role1020==1)copy(P[c01020[b]%A],P[c01020[b]%A]+N,d);}\nvector<int> any1020;vector<int>& choices1020(int c){return c<0?any1020:freeletters[c];}\nvector<Interval> intervals;')
    src=src.replace('int cls(int a){','int cls(int a){if(a<0)return -1;')
    src=src.replace('int cost(int x,int y){return cls(x)!=cls(y);}','int cost(int x,int y){return x<0?0:cls(x)!=cls(y);}')
    src=src.replace('freeletters[crib[b][t]]','choices1020(crib[b][t])').replace('freeletters[crib[b][s]]','choices1020(crib[b][s])')
    src=src.replace('iota(s.d,s.d+N,0);return jforest(s,b,0,0,E);','reset1020(s.d,b);return jforest(s,b,0,0,E);')
    src=src.replace('iota(s.d,s.d+N,0);\n  bool fixedok','reset1020(s.d,b==B?0:b);\n  bool fixedok')
    src=src.replace('for(int b=0;b<B;b++)iota(s.d[b],s.d[b]+N,0);','for(int b=0;b<B;b++)reset1020(s.d[b],b);')
    src=src.replace('if(argc!=2)return 4;','if(argc!=4)return 4;role1020=stoi(argv[2]);{ifstream mf(argv[3]);for(int b=0;b<BB;b++)mf>>c01020[b];if(!mf)return 7;}')
    src=src.replace('for(int a=0;a<A;a++){rs[a]=','for(int a=0;a<A;a++)any1020.push_back(a);for(int a=0;a<A;a++){rs[a]=')
    (ROOT/'scripts/fs1020_tolerant.cpp').write_text(src)
    ls=(LANE3/'scripts/lg1013_engine.cpp').read_text()
    ls=ls.replace('int pulls[30][30][NN], action[30][NN], keyword[4];','int pulls[30][30][NN], action[30][NN], keyword[4];\nint role1020=0,c01020[BB]{};')
    ls=ls.replace('if(t<(int)crib[b].size()){','if(t<(int)crib[b].size()&&crib[b][t]>=0){')
    ls=ls.replace('(z.pos<(int)crib[b].size()&&aa!=crib[b][z.pos])','(z.pos<(int)crib[b].size()&&crib[b][z.pos]>=0&&aa!=crib[b][z.pos])')
    ls=ls.replace('(z.pos<(int)crib[b].size()&&a!=crib[b][z.pos])','(z.pos<(int)crib[b].size()&&crib[b][z.pos]>=0&&a!=crib[b][z.pos])')
    ls=ls.replace('if(argc<3)return 8;','if(argc!=5)return 8;role1020=stoi(argv[3]);{ifstream mf(argv[4]);for(int b=0;b<BB;b++)mf>>c01020[b];if(!mf)return 7;}')
    ls=ls.replace('  if(arm==1){\n','  for(int b=0;b<B;b++){iota(initial.body[b].deck.begin(),initial.body[b].deck.begin()+N,0);if(role1020==1)copy(action[c01020[b]%A],action[c01020[b]%A]+N,initial.body[b].deck.begin());}\n  if(arm==1){\n')
    (ROOT/'scripts/fs1020_language.cpp').write_text(ls)
    builds=[]
    for kind in ['tolerant','language']:
        source=ROOT/f'scripts/fs1020_{kind}.cpp';target=G/kind
        subprocess.run(['clang++','-O3','-std=c++17',str(source),'-o',str(target)],check=True)
        builds.append(dict(kind=kind,source_sha256=sha(source),binary_sha256=sha(target)))
    import shutil
    for A in [27,30]:shutil.copyfile(ROOT/f'results/joint_bound_1008_20261104/generated/tables/{A}_M61_A4.actions',G/f'tables/{A}_M61_A4.actions')
    write(R/'BUILD1020.json',dict(builds=builds,KEY='Per-body initial pull is the c0 mod A action. All positional oracles, including joined forests, use that reset.',CT='Prepend ciphertext c0 and an unconstrained zero-cost plaintext slot (-1) before each supplied body crib. Every following glyph/action is retained.',historical_files_changed=False))
    checkpoint('stage1_build_checkpoint',built=len(builds))
if __name__=='__main__':main()
