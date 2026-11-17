"""Reproduce the task-local FREQBANK solver from the allowed 1381 source."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
s = (root / 'scripts/ng1381_refill.cpp').read_text().replace('"ng1381_support.h"', '"fb1385_support.h"')
s = s.replace('struct Solver{', '''struct Solver{
 bool freq_order=false; int ng_cap=64; vector<int> knownfreq;
 bool diag=false,tracker=false; string trackpath="-"; vector<int> truthvals;
 ofstream graph,expanded_log,truthlog;
 void loadtracker(){
  if(trackpath=="-")return;tracker=true;ifstream f(trackpath);
  vector<vector<int>> vals(adj.size(),vector<int>(n,-1));
  for(int&r:vals[a])f>>r;for(int x=0;x<a;++x)for(int&r:vals[x]){f>>r;r=(r+1)%n;}
  if(!f)throw runtime_error("bad logging truth key");
  bool change=true;while(change){change=false;for(auto l:links)if(vals[l.b][0]>=0&&vals[l.c][0]<0){for(int r=0;r<n;++r)vals[l.c][r]=vals[l.b][vals[l.f][r]];change=true;}}
  truthvals.assign(d.size(),-1);for(int p=0;p<int(vals.size());++p)for(int r=0;r<n;++r){if(vals[p][r]<0)throw runtime_error("unrooted logging trajectory");truthvals[ix(p,r)]=vals[p][r];truthvals[ix(p,vals[p][r],true)]=r;}
 }
 bool truthcompatible(){if(!tracker)return false;for(size_t v=0;v<d.size();++v)if(!(d[v]&(Mask(1)<<truthvals[v])))return false;return true;}
''')
start = s.index(' int prefix_choice(){')
end = s.index('\n // A frozen1370', start)
block = s[start:end]
old = '    if(cnt<sz||(cnt==sz&&weight>score)){sz=cnt;score=weight;bv=v;}'
assert block.count(old) == 1
# Exact 1378 condition, with ascending letter/cell iteration as its final tie.
block = block.replace(old, '''    if(freq_order&&p<a){weight=knownfreq[p];
     if(bv<0||weight>score||(weight==score&&cnt<sz)){sz=cnt;score=weight;bv=v;}}
    else if(!freq_order&&(cnt<sz||(cnt==sz&&weight>score))){sz=cnt;score=weight;bv=v;}''')
s = s[:start] + block + s[end:]
s = s.replace('tries<64', 'tries<ng_cap')
s = s.replace('void ng_output(ostream&o){', 'void ng_output(ostream&o){\n  o<<"\\\"freq_order\\\":"<<(freq_order?"true":"false")<<",\\\"ng_cap\\\":"<<ng_cap<<",";')
old = 'struct BeamState{vector<Mask> domains;double priority;int decided,depth;uint64_t serial;vector<uint32_t> decisions;};'
s = s.replace(old, 'struct FrozenBeamSize{vector<Mask> domains;double priority;int decided,depth;uint64_t serial;vector<uint32_t> decisions;};\n struct BeamState{vector<Mask> domains;double priority;int decided,depth;uint64_t serial;vector<uint32_t> decisions;bool truth=false;};')
s = s.replace('(sizeof(BeamState)-sizeof(vector<uint32_t>))', '(sizeof(FrozenBeamSize)-sizeof(vector<uint32_t>))')
s = s.replace('auto enqueue=[&](int depth){', 'auto enqueue=[&](int depth,uint64_t parent=UINT64_MAX,int edge_v=-1,Mask edge_mask=0){')
s = s.replace('   frontier.insert(std::move(st));', '''   if(diag)graph<<st->serial<<' '<<parent<<' '<<depth<<' '<<edge_v<<' '<<edge_mask<<' '<<st->priority<<' '<<st->decided<<'\\n';
   st->truth=truthcompatible();
   frontier.insert(std::move(st));''')
s = s.replace('frontier.erase(frontier.begin());++beam_pruned;', 'if(tracker&&(*frontier.begin())->truth)truthlog<<"PRUNE "<<(*frontier.begin())->serial<<\' \'<<(*frontier.begin())->depth<<\' \'<<(*frontier.begin())->priority<<\'\\n\';frontier.erase(frontier.begin());++beam_pruned;')
s = s.replace('   auto it=prev(frontier.end());auto st=*it;frontier.erase(it);if(ng_contains(st->decisions))continue;', '''   int truthrank=-1,truthdepth=-1;double truthpriority=0;
   if(tracker){int rank=0;for(auto ri=frontier.rbegin();ri!=frontier.rend();++ri){++rank;if((*ri)->truth){truthrank=rank;truthdepth=(*ri)->depth;truthpriority=(*ri)->priority;break;}}}
   auto it=prev(frontier.end());auto st=*it;frontier.erase(it);if(ng_contains(st->decisions))continue;
   if(diag)expanded_log<<st->serial<<' '<<st->depth<<' '<<st->priority<<' '<<st->decided<<'\\n';
   if(tracker)truthlog<<"POP "<<st->serial<<' '<<st->depth<<' '<<st->truth<<' '<<truthrank<<' '<<truthdepth<<' '<<truthpriority<<' '<<frontier.size()<<'\\n';''')
s = s.replace('if(ok&&propagate())enqueue(depth+1);else{++fails;learn(decisions);', 'if(ok&&propagate())enqueue(depth+1,st->serial,bv,allowed);else{++fails;learn(decisions);')
s = s.replace('  string spath;in>>spath>>beam_width;', '  knownfreq.assign(a,0);for(const auto&row:knowntext)for(int x:row)if(x>=0)++knownfreq[x];loadtracker();\n  string spath;in>>spath>>beam_width;')
s = s.replace('if(arg=="--nogood")s.nogood=true;', '''if(arg=="--nogood")s.nogood=true;if(arg=="--freq-order")s.freq_order=true;if(arg=="--ng-cap"){s.ng_cap=stoi(argv[++i]);if(s.ng_cap<0)throw runtime_error("negative ng cap");s.nogood=true;}
 if(arg=="--diag"){s.diag=true;s.graph.open(s.out+".graph");s.expanded_log.open(s.out+".expanded");s.graph.precision(17);s.expanded_log.precision(17);}
 if(arg=="--truth-log"){s.trackpath=argv[++i];s.truthlog.open(s.out+".truth");s.truthlog.precision(17);}''')
(root / 'scripts/fb1385_refill.cpp').write_text(s)
(root / 'scripts/fb1385_support.h').write_text((root / 'scripts/ng1381_support.h').read_text())
