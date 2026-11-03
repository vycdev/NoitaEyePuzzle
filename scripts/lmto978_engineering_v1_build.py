"""Reproduce the preserved pre-pilot frontier-order regression; no formal credit."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'scripts/tone975_solver.cpp').read_text()
s=s.replace('#include <vector>','#include <vector>\n#include <cmath>\n#include <cassert>\n#include <limits>')
s=s.replace('struct Solver{','''struct Solver{
 bool language=false,orderDeferred=false;int discrepancyBound=0;
 uint64_t lmChoices=0,lmCandidates=0,lmDeferrals=0;
 vector<vector<float>> logp;vector<vector<pair<int,int>>> occurrences;
 vector<pair<int,int>> readerOccurrence;
 void loadmodel(string path){
  ifstream f(path,ios::binary);uint32_t maxk=0;f.read((char*)&maxk,4);
  if(maxk!=5)throw runtime_error("bad ordering model");logp.resize(6);
  int n=1;for(int k=1;k<=5;k++){n*=27;logp[k].resize(n);f.read((char*)logp[k].data(),4*n);}
  if(!f)throw runtime_error("short ordering model");language=true;
 }
 int boundvalue(int id,int choice,int value){return id==choice?value:pop(dom[id])==1?first(dom[id]):-1;}
 double termscore(int b,int t,int choice,int value,int maxorder){
  int letter=boundvalue(pid[b][t],choice,value);if(letter<0)return 0;
  vector<int> context;for(int u=t-1;u>=0&&(int)context.size()<maxorder-1;u--){
   int v=boundvalue(pid[b][u],choice,value);if(v<0)break;context.push_back(v);
  }
  int ix=0;for(auto it=context.rbegin();it!=context.rend();it++)ix=ix*27+*it;
  ix=ix*27+letter;return logp[context.size()+1][ix];
 }
 double letterscore(int id,int value){
  double score=0;for(auto bt:occurrences[id]){
   int b=bt.first,t=bt.second;
   score+=.5*(termscore(b,t,id,value,4)+termscore(b,t,id,value,5));
   for(int u=t+1;u<(int)pid[b].size()&&u<=t+4;u++){
    if(pop(dom[pid[b][u]])!=1)break;
    score+=.5*(termscore(b,u,id,value,4)+termscore(b,u,id,value,5));
   }
  }return score;
 }
 bool isletter(int id){return id>=extraStart&&id<extraStart+(int)pvar.size();}
 bool isreader(int id){return id>=extraStart+(int)pvar.size()&&id<totalVars;}
 double valuescore(int id,int v){
  if(isletter(id))return letterscore(id,v);
  if(isreader(id)){
   auto bt=readerOccurrence[id];int b=bt.first,t=bt.second,h=min(3,t);
   for(int u=max(0,t-3);u<t;u++){if(pop(dom[pid[b][u]])!=1)return 0;h+=first(dom[pid[b][u]]);}
   int a=(v-h)%27;if(a<0)a+=27;return letterscore(pid[b][t],a);
  }return 0;
 }
 vector<int> languageorder(int choice,vector<int> order){
  if(!language||(!isletter(choice)&&!isreader(choice)))return order;
  lmChoices++;vector<pair<double,int>> scored;
  for(int v:order)scored.push_back({-valuescore(choice,v),v});
  stable_sort(scored.begin(),scored.end());vector<int> result;
  for(auto sv:scored)result.push_back(sv.second);
  // A runtime multiset guard catches any candidate accidentally lost by ordering.
  auto check=result;sort(check.begin(),check.end());auto old=order;sort(old.begin(),old.end());
  if(check!=old)throw runtime_error("ordering dropped/duplicated a candidate");
  lmCandidates+=result.size();return result;
 }
''')
s=s.replace('bool dfs(int depth=0){','bool dfs(int depth=0,int discrepancy=0){')
s=s.replace(' bool witness(){',''' bool witness(){
   // Failed leaves must not turn inferred letters into persistent input cribs.
   auto original=pt;bool ok=witness_impl();if(!ok)pt=original;return ok;
 }
 bool witness_impl(){''')
needle='   if(choice<0)return witness();'
assert needle in s
s=s.replace(needle,'''   // Language can choose a frontier class once its preceding window is bound.
   // Cheap physical binary/ternary splits retain V3's priority.
   if(language&&best>=400){int frontier=-1,earliest=1000000;
    for(int b=0;b<(int)pid.size();b++)for(int t=0;t<(int)pid[b].size();t++){
     int id=pid[b][t];if(pop(dom[id])<2)continue;bool ready=true;
     for(int u=max(0,t-3);u<t;u++)if(pop(dom[pid[b][u]])!=1)ready=false;
     if(ready&&t<earliest){earliest=t;frontier=id;}
    }if(frontier>=0)choice=frontier;
   }
   if(choice<0)return witness();''')
needle='   for(int p:order){size_t mark=trail.size();if(narrow(choice,bit(p))&&dfs(depth+1))return true;undo(mark);if(cubeTimedout)return false;}'
assert needle in s
s=s.replace(needle,'''   order=languageorder(choice,order);int rank=0;
   for(int p:order){
    int next=discrepancy+((language&&(isletter(choice)||isreader(choice)))?rank:0);rank++;
    if(next>discrepancyBound&&language){orderDeferred=true;lmDeferrals++;continue;}
    size_t mark=trail.size();if(narrow(choice,bit(p))&&dfs(depth+1,next))return true;
    undo(mark);if(cubeTimedout)return false;
   }''')
needle='   queued.resize(auxBase+aux.size());auxadj.resize(totalVars);'
s=s.replace(needle,'''   occurrences.resize(totalVars);readerOccurrence.resize(totalVars);
   for(int b=0;b<(int)pid.size();b++)for(int t=0;t<(int)pid[b].size();t++){
    occurrences[pid[b][t]].push_back({b,t});readerOccurrence[sid[b][t]]={b,t};
   }
'''+needle)
s=s.replace('cubeTimedout=false;cubeDeadline=cap;', 'cubeTimedout=false;orderDeferred=false;cubeDeadline=cap;')
s=s.replace('if(cubeTimedout){cubesCapped++;nextActive.push_back(o);}', 'if(cubeTimedout||orderDeferred){cubesCapped++;nextActive.push_back(o);}')
s=s.replace('active=nextActive;slice*=4;cubeDeadline=cap;', 'active=nextActive;slice*=4;cubeDeadline=cap;if(language)discrepancyBound=discrepancyBound==0?1:discrepancyBound>100000000?std::numeric_limits<int>::max()/2:discrepancyBound*2;')
s=s.replace('if(argc!=3)return 2;', 'if(argc!=3&&argc!=4)return 2;')
s=s.replace('if(argc!=3&&argc!=4)return 2;', '''if(argc==3&&string(argv[1])=="--order-control"){
 Solver z;z.loadmodel(argv[2]);z.extraStart=0;z.totalVars=1;z.pvar={0};z.occurrences.resize(1);
 try{auto order=z.languageorder(0,{0,1,2});if(order!=vector<int>({0,1,2}))return 7;return 0;}
 catch(const exception&e){cerr<<e.what()<<"\\n";return 8;}
 }
 if(argc!=3&&argc!=4)return 2;''')
s=s.replace('s.stopfile=string(argv[1])+".STOP";', 'if(argc==4)s.loadmodel(argv[3]);s.stopfile=string(argv[1])+".STOP";')
s=s.replace('if(solved){f<<', 'f<<",\\"language_choices\\":"<<lmChoices<<",\\"language_candidates\\":"<<lmCandidates<<",\\"language_deferrals\\":"<<lmDeferrals<<",\\"discrepancy_bound\\":"<<discrepancyBound;\n   if(solved){f<<')
(R/'results/lm_tied_one_978_20261103/generated/engineering_v1/rebuilt.cpp').write_text(s)
