"""Make a task-local complete row-ordered version of the saved W4 refill.

The native inherited propagators/catalogue/physical certifier are preserved.
Only vote mode chooses whole rows; it tries voted rows then every remaining
legal catalogue row, without a beam. The saved original binary is also used.
"""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/as1384'
s=(G/'em1379_refill.cpp').read_text()
s=s.replace('#define main frozen_1298_main\n#include "tt1298_search.cpp"\n#undef main', '#include "as1384_compat.hpp"')
at=s.index(' void run(){')
s=s[:at]+r'''
 bool vote_mode=false;
 vector<vector<vector<int>>> votes;
 vector<int> row_order;
 uint64_t row_children=0;
 struct BranchReceipt{int letter,choice;uint64_t begin,nodes;int deepest;bool refuted;};
 vector<BranchReceipt> branch_receipts;
 void readvotes(string path){
  ifstream f(path);int aa,nn;f>>aa>>nn;if(aa!=a||nn!=n)throw runtime_error("vote dimensions");
  votes.resize(a);for(int x=0;x<a;++x){int count;f>>count;while(count--){vector<int> r(n);for(int&v:r)f>>v;votes[x].push_back(r);}}
  if(!f)throw runtime_error("bad votes");
  vector<int> supplied(a,0);for(const auto&body:knowntext)for(int x:body)if(x>=0)++supplied[x];
  for(int x=1;x<a;++x)row_order.push_back(x);
  stable_sort(row_order.begin(),row_order.end(),[&](int x,int y){return supplied[x]>supplied[y]||(supplied[x]==supplied[y]&&x<y);});
 }
 bool whole(int x){for(int r=0;r<n;++r)if(pc(d[ix(x,r)])!=1)return false;return true;}
 int vote_dfs(int depth){
  if(elapsed()>=cap||(node_limit&&nodes>=node_limit))throw Stop();
  if(elapsed()-lastwrite>5)output();
  partial();++nodes;maxdepth=max(maxdepth,depth);bestfixed=max(bestfixed,fixed());
  int x=-1;for(int z:row_order)if(!whole(z)){x=z;break;}
  if(x<0)return dfs(depth,UINT64_MAX);
  Mask forced=0;for(int r=0;r<n;++r)if(!(d[ix(x,r)]&(Mask(1)<<((r+1)%n))))forced|=Mask(1)<<r;
  auto visit=[&](const vector<int>& dense,int choice){
   size_t mark=trail.size();uint64_t before=nodes;int receipt=-1;
   // Audit voted alternatives only; catalogue fallback is still complete.
   if(choice>=0){receipt=branch_receipts.size();branch_receipts.push_back({x,choice,before,0,maxdepth,false});}
   ++row_children;bool ok=true;for(int r=0;r<n&&ok;++r)ok=assign(x,r,(dense[r]+1)%n);
   if(ok)ok=propagate();int result=0;
   try{if(ok)result=vote_dfs(depth+1);else ++fails;}
   catch(Stop&){if(receipt>=0){branch_receipts[receipt].nodes=nodes-before;branch_receipts[receipt].deepest=maxdepth;}undo(mark);throw;}
   if(receipt>=0){branch_receipts[receipt].nodes=nodes-before;branch_receipts[receipt].deepest=maxdepth;branch_receipts[receipt].refuted=!result;}
   undo(mark);return result;
  };
  set<vector<int>> tried;
  for(int j=0;j<int(votes[x].size());++j){const auto&dense=votes[x][j];Row row;
   for(int r=0;r<n;++r)if(dense[r]!=r){if(row.len==4)throw runtime_error("non-W4 vote");row.site[row.len]=r;row.image[row.len++]=dense[r];row.support|=Mask(1)<<r;}
   if(!candidate(x,row,forced))continue;tried.insert(dense);int result=visit(dense,j);if(result)return result;
  }
  for(size_t j=0;j<catalogue.size();++j){
   if((j&255)==0&&elapsed()>=cap)throw Stop();
   const auto& row=catalogue[j];if(!candidate(x,row,forced))continue;
   vector<int> dense(n);iota(dense.begin(),dense.end(),0);for(int k=0;k<row.len;++k)dense[row.site[k]]=row.image[k];
   if(tried.count(dense))continue;int result=visit(dense,-1);if(result)return result;
  }return 0;
 }
 void branch_output(){
  ofstream f(out+".branches.json");f<<"{\"row_children\":"<<row_children<<",\"votes\":[";
  for(size_t j=0;j<branch_receipts.size();++j){if(j)f<<',';const auto&r=branch_receipts[j];f<<"{\"letter\":"<<r.letter<<",\"choice\":"<<r.choice<<",\"nodes\":"<<r.nodes<<",\"maxdepth_global\":"<<r.deepest<<",\"refuted\":"<<(r.refuted?"true":"false")<<'}';}f<<"]}\n";
 }
''' +s[at:]
s=s.replace('int result=emit?emit_dfs(0,lim):dfs(0,lim);', 'int result=vote_mode?vote_dfs(0):(emit?emit_dfs(0,lim):dfs(0,lim));')
s=s.replace('}catch(Stop&){status="CAPPED";}output();', '}catch(Stop&){status="CAPPED";}output();if(vote_mode)branch_output();')
s=s.replace('if(argc<3||argc>7)return 2;', 'if(argc<3||argc>8)return 2;')
s=s.replace('try{s.read(argv[1]);s.run();}', 'try{s.read(argv[1]);if(argc==8){s.vote_mode=true;s.readvotes(argv[7]);}s.run();}')
(G/'refill_votes.cpp').write_text(s)
