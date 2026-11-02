"""Produce a trace-only copy; the old numerical solver is never edited."""
from common888 import *
s=(OLD/'LU.cpp').read_text()
s=s.replace('struct Solver{','struct Solver{\n vector<pair<int,int>> trail;vector<vector<pair<int,int>>> samples;vector<int> sampledepth; vector<uint64_t> depthnodes=vector<uint64_t>(100),bodynodes;vector<int> bestsizes,bestlengths;State root;bool tracing=true;uint64_t sample_rng=888;\n')
s=s.replace('if(traced>deepest){deepest=traced;best=s.plain;}','''if(traced>deepest){deepest=traced;best=s.plain;bestlengths.clear();bestsizes.clear();for(int b=0;b<B;b++){bestlengths.push_back(s.plain[b].size());int t=s.plain[b].size();if(t<(int)cipher[b].size())bestsizes.push_back(countbits(s.dom[cipher[b][t]]));else bestsizes.push_back(0);}}''')
s=s.replace('nodes++;if(elapsed()', 'nodes++;if(depth>=(int)depthnodes.size())depthnodes.resize(depth+1);depthnodes[depth]++;if(elapsed()')
s=s.replace('if(status<0){conflicts++;return false;}', '''if(status<0){conflicts++;if(tracing){sample_rng=sample_rng*6364136223846793005ULL+1;uint64_t at=conflicts<=32?conflicts-1:sample_rng%conflicts;if(at<32){if(samples.size()<32){samples.push_back(trail);sampledepth.push_back(depth);}else{samples[at]=trail;sampledepth[at]=depth;}}}return false;}''')
s=s.replace('Mask m=s.dom[c];while(m){int p=first(m);m&=m-1;State child=s;child.dom[c]=bit(p);branches++;if(dfs(move(child),depth+1))return true;if(timeout)return false;}', '''for(int b=0;b<B;b++){int t=s.plain[b].size();if(t<(int)cipher[b].size()&&cipher[b][t]==c){bodynodes[b]++;break;}}
  Mask m=s.dom[c];while(m){int p=first(m);m&=m-1;State child=s;child.dom[c]=bit(p);branches++;trail.push_back({c,p});bool ok=dfs(move(child),depth+1);trail.pop_back();if(ok)return true;if(timeout)return false;}''')
s=s.replace('start=chrono::steady_clock::now();dfs(move(s),0);','root=s;bodynodes.assign(B,0);start=chrono::steady_clock::now();dfs(move(s),0);')
s=s.replace('o<<"}\\n";',r'''o<<",\"diagnosis\":{\"depth_nodes\":";vec(vector<int>(depthnodes.begin(),depthnodes.end()));o<<",\"branch_body_nodes\":";vec(vector<int>(bodynodes.begin(),bodynodes.end()));o<<",\"best_body_lengths\":";vec(bestlengths);o<<",\"best_frontier_domain_sizes\":";vec(bestsizes);o<<",\"letter_decisions\":0,\"label_decisions\":"<<branches<<",\"conflict_samples\":[";
  auto bad=[&](const vector<pair<int,int>>&ds){Solver q=*this;q.tracing=false;q.samples.clear();State st=root;for(auto [c,p]:ds)st.dom[c]&=bit(p);int choice;return q.propagate(st,choice)<0;};
  for(size_t si=0;si<samples.size();si++){if(si)o<<',';auto core=samples[si];vector<int> levels;for(int i=0;i<(int)core.size();i++)levels.push_back(i+1);bool reproduced=bad(core);if(reproduced){for(int j=(int)core.size()-1;j>=0;j--){auto v=core;v.erase(v.begin()+j);if(bad(v)){core=v;levels.erase(levels.begin()+j);}}}o<<"{\"depth\":"<<sampledepth[si]<<",\"reproduced\":"<<(reproduced?"true":"false")<<",\"core_levels\":";vec(levels);o<<",\"core\":[";for(size_t j=0;j<core.size();j++){if(j)o<<',';o<<'['<<core[j].first<<','<<core[j].second<<']';}o<<"]}";}
  o<<"]}}\n";''')
assert 'diagnosis' in s and 'conflict_samples' in s
(D/'LU_trace.cpp').write_text(s)
subprocess.run(['clang++','-std=c++17','-O3',str(D/'LU_trace.cpp'),'-o',str(G/'LU_trace')],check=True)
checkpoint('diagnosis_build')
