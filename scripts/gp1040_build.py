"""Copy GROW2; preserve ranking, frontier, propagation and scheduling verbatim."""
from gp1040_common import *
def main():
    clock('engine_build_start')
    source=(ROOT/'scripts/gr1029_engine.cpp').read_text()
    assert sha(ROOT/'scripts/gr1029_engine.cpp')==read(OLD/'ENGINE1029.json')['source']['sha256']
    score=source[source.index('double score2('):source.index('Node childNode(')]
    replacement='''double score2(const Node&p,const Ev&e,int a){
 if(!gpNew)return gpOldScore(p,e,a);
 double v=p.score;for(int j:e.bodies){std::string prefix;for(int k=0;k<e.pos;k++)prefix+=char(97+p.text[j][k]);
 auto it=gpCache.find(prefix);if(it==gpCache.end()){if(gpCache.size()>100000)gpCache.clear();it=gpCache.emplace(prefix,gpPrior.distribution(prefix,gpWord)).first;}
 v+=std::log(it->second[a]);}return v;
}
'''
    source=source.replace('constexpr int DEPTH2=40;','#include "gp1040_prior.hpp"\ngp1040::Prior gpPrior;bool gpNew=false,gpWord=false;std::string gpPath;std::unordered_map<std::string,std::array<double,32>> gpCache;\nconstexpr int DEPTH2=40;')
    source=source.replace(score,score.replace('double score2(','double gpOldScore(')+replacement)
    old='else if(v=="--waves"&&i+1<argc)maxWaves=stoi(argv[++i]);'
    new=old+'else if(v=="--prior"&&i+1<argc){gpPath=argv[++i];gpNew=true;}else if(v=="--word")gpWord=true;'
    assert old in source;source=source.replace(old,new)
    source=source.replace(' while(true){\n  int width',' if(gpNew)gpPrior.load(gpPath);\n while(true){\n  gpCache.clear();\n  int width')
    p=ROOT/'scripts/gp1040_engine.cpp';p.write_text(source)
    subprocess.run(['clang++','-std=c++17','-O3',str(p),'-o',str(G/'grow_prior')],check=True)
    write(R/'ENGINE1040.json',dict(status='BUILT_SCORE_ONLY',source=pin(p),binary=pin(G/'grow_prior'),parent=pin(ROOT/'scripts/gr1029_engine.cpp'),header=pin(ROOT/'scripts/gp1040_prior.hpp'),changes='score2 dispatch plus prior loading and bounded probability memoization; parent score retained byte-for-byte under gpOldScore; all scheduling/ranking/8192frontier/physical propagation unchanged',width=8192,builder=pin(__file__)))
    clock('engine_build_complete')
if __name__=='__main__':main()
