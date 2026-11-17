"""Reproduce the emission-order copy from the frozen WIDEREFILL source."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
s=(ROOT/'scripts/wr1377_refill.cpp').read_text()
s=s.replace('// WIDEREFILL/1377:', '// EMITBRANCH/1379: emission observations before prefix MRV. WIDEREFILL/1377:',1)
s=s.replace(' bool w4=true;', ''' bool w4=true,emit=false;
 vector<vector<int>> chosen;vector<vector<int>> prefix_states;
 uint64_t emission_branches=0,dependency_branches=0,scored_characters=0,score_calls=0,expanded_decided=0;
 int maximum_decided=0;
''',1)
s=s.replace(' o<<"{\\"reference_cache_hits\\":', ' o<<"{\\"branching\\":\\""<<(emit?"emit":"mrv")<<"\\",\\"emission_branches\\":"<<emission_branches<<",\\"dependency_branches\\":"<<dependency_branches<<",\\"scored_characters\\":"<<scored_characters<<",\\"score_calls\\":"<<score_calls<<",\\"expanded_decided\\":"<<expanded_decided<<",\\"maximum_decided\\":"<<maximum_decided<<",\\"reference_cache_hits\\":',1)
# Exact emission observation, represented by the unchanged permutation domains.
# A chosen letter is an exact constraint, never a claim of a complete certificate.
at=s.index(' int prefix_choice(){')
s=s[:at]+r'''
 struct EmissionDecision{int cell=-1,b=-1,t=-1;bool bad=false;};
 void emission_init(){
  chosen=knowntext;prefix_states.resize(knowntext.size());
  for(size_t b=0;b<knowntext.size();++b){int state=a;
   for(size_t t=0;t<knowntext[b].size()&&knowntext[b][t]>=0;++t){prefix_states[b].push_back(state);
    if(t+1<knowntext[b].size()&&knowntext[b][t+1]>=0){int next=-1;for(const auto&l:links)if(l.b==state&&l.f==knowntext[b][t]){next=l.c;break;}
     if(next<0)throw runtime_error("missing prefix state");state=next;}
   }
  }
 }
 // Intersect reachable sites for the exact observation deck_t[reader[x]]=g.
 // Only singleton endpoints are reduced; all other path choices remain live.
 // This does not change any existing permutation or composition propagator.
 EmissionDecision explain(int b,int t){
  int base=max(0,int(prefix_states[b].size())-1),baseperm=prefix_states[b].empty()?a:prefix_states[b].back();
  vector<int> path;for(int j=t-1;j>=base;--j){if(chosen[b][j]<0)throw runtime_error("nonchronological emission");path.push_back(chosen[b][j]);}path.push_back(baseperm);
  int len=path.size();vector<Mask> reach(len+1),back(len+1),live(len+1);
  EmissionDecision result;
  while(true){
   reach[0]=Mask(1)<<readers[chosen[b][t]];
   for(int j=0;j<len;++j){reach[j+1]=0;Mask m=reach[j];while(m){int r=bit(m);m&=m-1;reach[j+1]|=d[ix(path[j],r)];}}
   back[len]=Mask(1)<<fullcipher[b][t];
   for(int j=len-1;j>=0;--j){back[j]=0;Mask m=back[j+1];while(m){int r=bit(m);m&=m-1;back[j]|=d[ix(path[j],r,true)];}}
   for(int j=0;j<=len;++j){live[j]=reach[j]&back[j];if(!live[j]){result.bad=true;return result;}}
   size_t before=trail.size();
   for(int j=0;j<len;++j){
    if(pc(live[j])==1&&!reduce(ix(path[j],bit(live[j])),live[j+1])){result.bad=true;return result;}
    if(pc(live[j+1])==1&&!reduce(ix(path[j],bit(live[j+1]),true),live[j])){result.bad=true;return result;}
   }
   if(trail.size()==before)break;if(!propagate()){result.bad=true;return result;}
  }
  int sz=100;double weight=-1;
  for(int j=0;j<len;++j){
   // Both endpoint orientations are exact partitions; choose MRV among cells
   // whose input is already forced on this emission's viable path.
   for(int inv=0;inv<2;++inv){int endpoint=inv?j+1:j;if(pc(live[endpoint])!=1)continue;
    int v=ix(path[j],bit(live[endpoint]),inv),cnt=pc(d[v]);if(cnt<2)continue;
    double w=path[j]<a?freq[path[j]]+activity[path[j]]:1.;
    if(cnt<sz||(cnt==sz&&w>weight)){sz=cnt;weight=w;result.cell=v;}
   }
  }
  return result;
 }
 EmissionDecision emission_choice(){
  // Global position first, then message order. A pending observation is fully
  // explained before a later hidden letter is chosen.
  size_t longest=0;for(const auto&r:chosen)longest=max(longest,r.size());
  for(size_t t=0;t<longest;++t)for(size_t b=0;b<chosen.size();++b){
   if(t>=chosen[b].size()||knowntext[b][t]>=0)continue;
   if(chosen[b][t]<0)return EmissionDecision{-1,int(b),int(t),false};
   auto result=explain(b,t);if(result.bad||result.cell>=0)return result;
  }return EmissionDecision{};
 }
 Partial emission_score(){
  Partial p;
  for(size_t b=0;b<chosen.size();++b){vector<int> body;
   for(size_t t=0;t<chosen[b].size();++t){int x=chosen[b][t];if(x<0)break;
    if(knowntext[b][t]<0){p.sum+=Sletter(body,x);++p.decided;}body.push_back(x);
   }p.text.push_back(std::move(body));
  }return p;
 }
 int emit_dfs(int depth,uint64_t limit){
  if(elapsed()>=cap)throw Stop();if(nodes>=limit)return 2;
  if(elapsed()-lastwrite>5)output();partial();++nodes;maxdepth=max(maxdepth,depth);bestfixed=max(bestfixed,fixed());
  size_t mark=trail.size();auto goal=emission_choice();if(goal.bad){undo(mark);++fails;return 0;}
  if(goal.b>=0){++emission_branches;
   for(int x=0;x<a;++x){chosen[goal.b][goal.t]=x;int result=emit_dfs(depth+1,limit);undo(mark);if(result){chosen[goal.b][goal.t]=-1;return result;}}
   chosen[goal.b][goal.t]=-1;return 0;
  }
  int bv=goal.cell;if(bv>=0)++dependency_branches;else bv=prefix_choice();
  if(bv<0){vector<vector<int>> text;bv=trace(text);if(bv==-2){++invalid_suffixes;undo(mark);return 0;}
   if(bv==-1){if(!seen_text.count(text))leaf(canonical());else ++partial_text_revisits;undo(mark);return enumlim>0&&survivors>=uint64_t(enumlim)?1:0;}
  }
  int bp=bv/(2*n),br=bv%n;bool inv=(bv%(2*n))>=n;Mask opts=d[bv];int y=bit(opts),baseline=inv?(br+n-1)%n:(br+1)%n;
  if(bp<a&&support<n&&(opts&(Mask(1)<<baseline)))y=baseline;
  size_t split=trail.size();
  for(int arm=0;arm<2;++arm){bool ok=reduce(bv,arm==0?Mask(1)<<y:full&~(Mask(1)<<y));int result=0;
   if(ok&&propagate())result=emit_dfs(depth+1,limit);else{++fails;if(bp<a)activity[bp]+=1.;}undo(split);if(result){undo(mark);return result;}
  }undo(mark);return 0;
 }
''' +s[at:]
s=s.replace('int depth;uint64_t serial;','int depth;uint64_t serial;') # explicit stable source anchor below
s=s.replace('int decided,depth;uint64_t serial;','int decided,depth;uint64_t serial;vector<vector<int>> emission_text;')
s=s.replace('   Partial p=scorepartial();if(p.bad){++invalid_suffixes;return;}', '   Partial p=emit?emission_score():scorepartial();if(p.bad){++invalid_suffixes;return;}\n   scored_characters+=p.decided;++score_calls;maximum_decided=max(maximum_decided,p.decided);',1)
s=s.replace('st->serial=enqueued++;','st->serial=enqueued++;if(emit)st->emission_text=chosen;',1)
s=s.replace('if(elapsed()>=cap)throw Stop();if(elapsed()-lastwrite>5)output();','if(elapsed()>=cap||(node_limit&&nodes>=node_limit))throw Stop();if(elapsed()-lastwrite>5)output();',1)
s=s.replace('int depth=st->depth;\n   clearq();','int depth=st->depth;if(emit)chosen=std::move(st->emission_text);expanded_decided+=st->decided;\n   clearq();',1)
s=s.replace('   int bv=prefix_choice();','''   int bv=-1;
   if(emit){auto goal=emission_choice();if(goal.bad){++fails;continue;}
    if(goal.b>=0){++emission_branches;size_t mark=trail.size();
     for(int x=0;x<a;++x){chosen[goal.b][goal.t]=x;auto check=explain(goal.b,goal.t);
      if(!check.bad)enqueue(depth+1);else ++fails;undo(mark);
     }chosen[goal.b][goal.t]=-1;continue;
    }bv=goal.cell;if(bv>=0)++dependency_branches;
   }
   if(bv<0)bv=prefix_choice();''',1)
s=s.replace('int result=dfs(0,lim);','int result=emit?emit_dfs(0,lim):dfs(0,lim);',1)
s=s.replace('if(!ok){status="UNSAT";', 'if(emit)emission_init();\n  if(!ok){status="UNSAT";',1)
s=s.replace('if(argc!=3&&argc!=4&&argc!=5)return 2;','if(argc<3||argc>7)return 2;',1)
s=s.replace('if(argc==5)s.w4=', 'if(argc>=5)s.w4=',1)
s=s.replace('try{s.read(argv[1]);', 'if(argc>=6)s.emit=string(argv[5])=="emit";if(argc>=7)s.node_limit=stoull(argv[6]);try{s.read(argv[1]);',1)
(ROOT/'scripts/em1379_refill.cpp').write_text(s)
# Baseline only adds an external fixed-node stopping condition; no decisions change.
b=(ROOT/'scripts/wr1377_refill.cpp').read_text().replace('if(elapsed()>=cap)throw Stop();if(elapsed()-lastwrite>5)output();','if(elapsed()>=cap||nodes>=128)throw Stop();if(elapsed()-lastwrite>5)output();',1)
(ROOT/'generated/em1379/baseline.cpp').write_text(b)
