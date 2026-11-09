"""Owned local-route/prefix comparison from the preserved stage1 annealer.

This changes neither the frozen exact partial ladder nor its binary. Released
letters are inferred only by decoding a complete candidate key, never guessed.
"""
from tk1234_common import *
def source():
    s=(ROOT/'scripts/tk1234_anneal.cpp').read_text();assert sha(s.encode())==read(R/'BUILD_ANNEAL1234.json')['source']['sha256']
    s=s.replace('struct Chain{','struct Route{int left,right;V w1,w2;double weight;};\nstruct Chain{')
    s=s.replace('double score=0;int matches=0;','double score=0,local_score=0;V local_flags;int matches=0;')
    s=s.replace('VV ct,pt;','VV ct,pt,fullct;std::vector<Route> routes;std::vector<V> affected;J witness;bool solved=false,all_text=true;int fulltotal=0;double local_weight=2;')
    s=s.replace('ct=p.at("ciphertext").get<VV>();','ct=p.at("ciphertext").get<VV>();fullct=ct;local_weight=p.value("local_weight",2.0);')
    start=s.index(' void score(Chain&c){')
    s=s[:start]+'''
 void make_routes(){
  int maxgap=p.value("max_local_gap",42);routes.clear();std::vector<std::pair<int,int>> anchor(n,{-1,-1});
  for(size_t b=0;b<ct.size();b++)for(size_t t=0;t<ct[b].size();t++){int y=ct[b][t];if(anchor[y].first<0||int(t)<anchor[y].second)anchor[y]={(int)b,(int)t};}
  for(size_t b=0;b<ct.size();b++){V last(n,-1);for(int t=0;t<int(ct[b].size());t++){
   int y=ct[b][t],u=last[y];if(u>=0&&t-u<=maxgap){Route r{readers[pt[b][t]],readers[pt[b][u]],{},{},1.+40./(t-u+10.)};for(int v=t-1;v>=u;v--)r.w1.push_back(pt[b][v]);routes.push_back(r);}last[y]=t;
   auto [c,v]=anchor[y];if(c<0||c==int(b))continue;int d=0;while(d<std::min(t,v)&&pt[b][d]==pt[c][d])d++;
   if(t+v-2*d>maxgap)continue;Route r{readers[pt[b][t]],readers[pt[c][v]],{},{},1.+40./(t+v-2*d+10.)};for(int k=t-1;k>=d;k--)r.w1.push_back(pt[b][k]);for(int k=v-1;k>=d;k--)r.w2.push_back(pt[c][k]);if(r.left==r.right&&r.w1==r.w2)continue;routes.push_back(r);
  }}
  affected.assign(a,{});for(size_t i=0;i<routes.size();i++){std::vector<bool> used(a);for(int j:routes[i].w1)used[j]=true;for(int j:routes[i].w2)used[j]=true;for(int j=1;j<a;j++)if(used[j])affected[j].push_back(i);}
 }
 bool certify(const Chain&c){
  VV text;V which(n,-1);for(int j=0;j<a;j++)which[readers[j]]=j;
  for(size_t b=0;b<fullct.size();b++){V deck(n),pos(n),row;std::iota(deck.begin(),deck.end(),0);std::iota(pos.begin(),pos.end(),0);int offset=0;
   for(size_t t=0;t<fullct[b].size();t++){int logical=(pos[c.naming[fullct[b][t]]]-offset+n)%n,j=which[logical];if(j<0)return false;if(p.contains("crib")&&b<p["crib"].size()&&t<p["crib"][b].size()&&!p["crib"][b][t].is_null()&&p["crib"][b][t].get<int>()!=j)return false;row.push_back(j);offset=(offset+1)%n;auto&T=c.actions[j];
    for(auto pair:std::vector<std::pair<int,int>>{{T.u,T.v},{T.w,T.z}}){int u=(pair.first+offset)%n,v=(pair.second+offset)%n;std::swap(deck[u],deck[v]);pos[deck[u]]=u;pos[deck[v]]=v;}
   }text.push_back(row);
  }
  for(auto tie:p.value("copies",J::array()))for(int t=0;t<tie[4].get<int>();t++)if(text[tie[0].get<int>()][tie[1].get<int>()+t]!=text[tie[2].get<int>()][tie[3].get<int>()+t])return false;
  witness=J{{"T",table(c)},{"q",c.naming},{"plaintext",text}};solved=true;return true;
 }
 void local_score(Chain&c,int changed){
  if(c.local_flags.size()!=routes.size()){c.local_flags.assign(routes.size(),0);c.local_score=0;changed=-1;}
  auto update=[&](int i){auto&r=routes[i];int u=r.left,v=r.right;for(int j:r.w1)u=(value(c.actions[j],u)+1)%n;for(int j:r.w2)v=(value(c.actions[j],v)+1)%n;int ok=u==v;c.local_score+=r.weight*(ok-c.local_flags[i]);c.local_flags[i]=ok;};
  if(changed<0)for(size_t i=0;i<routes.size();i++)update(i);else for(int i:affected[changed])update(i);
 }
''' +s[start:]
    s=s.replace(' void score(Chain&c){',' void score(Chain&c,int changed=-1){')
    old='''  if(c.score>bestweight){best=c;bestweight=c.score;bestmatches=c.matches;}'''
    new='''  local_score(c,changed);c.score+=local_weight*c.local_score;
  if(c.score>bestweight){best=c;bestweight=c.score;bestmatches=c.matches;}
  if(c.matches==total&&!solved)certify(c);'''
    assert old in s;s=s.replace(old,new)
    s=s.replace('{"target_emissions",total}', '{"target_emissions",total},{"full_message_characters",fulltotal},{"local_routes",routes.size()},{"best_local_route_matches",std::accumulate(best.local_flags.begin(),best.local_flags.end(),0)},{"complete_key_witness",solved}')
    old='''J crib=p.value("crib",J::array());if(crib.size()!=ct.size())throw std::runtime_error("FULL_TEXT_REQUIRED");for(size_t b=0;b<ct.size();b++){if(crib[b].size()!=ct[b].size())throw std::runtime_error("FULL_TEXT_REQUIRED");V row;for(auto x:crib[b]){if(x.is_null())throw std::runtime_error("FULL_TEXT_REQUIRED");int j=x;if(j<0||j>=a)throw std::runtime_error("LETTER_RANGE");row.push_back(j);}pt.push_back(row);}'''
    new='''J crib=p.value("crib",J::array());if(crib.size()!=ct.size())throw std::runtime_error("NINE_CRIB_ROWS_REQUIRED");fulltotal=total;total=0;
  for(size_t b=0;b<ct.size();b++){if(crib[b].size()!=ct[b].size())throw std::runtime_error("CRIB_LENGTH");V row;for(auto x:crib[b]){if(x.is_null()){all_text=false;break;}int j=x;if(j<0||j>=a)throw std::runtime_error("LETTER_RANGE");row.push_back(j);}ct[b].resize(row.size());total+=row.size();pt.push_back(row);}'''
    assert old in s;s=s.replace(old,new)
    old='''for(auto c:p.value("copies",J::array()))for(int t=0;t<c[4].get<int>();t++)if(pt[c[0].get<int>()][c[1].get<int>()+t]!=pt[c[2].get<int>()][c[3].get<int>()+t])return false;'''
    new='''for(auto c:p.value("copies",J::array()))for(int t=0;t<c[4].get<int>();t++){int b=c[0],u=c[1].get<int>()+t,d=c[2],v=c[3].get<int>()+t;if(u<int(pt[b].size())&&v<int(pt[d].size())&&pt[b][u]!=pt[d][v])return false;}'''
    assert old in s;s=s.replace(old,new)
    s=s.replace('  int k=hasT?1:p.value("chains",12);','  make_routes();int k=hasT?1:p.value("chains",12);')
    s=s.replace('if(hasT&&bestmatches!=total){','if(hasT&&!solved&&(all_text||hasQ)){')
    s=s.replace('while(elapsed()<cap&&bestmatches!=total){','while(!hasT&&elapsed()<cap&&!solved){')
    old='''      if(rng()%100<80&&(old.v||old.z)){int k=rng()%4;int*pos[]={&next.u,&next.v,&next.w,&next.z};*pos[k]=rng()%n;ok=normalize(next)&&legal(next,j);}
      else if(rng()%100==0){next={};ok=legal(next,j);}else{next=random_action(j);ok=true;}
      proposals++;if(!ok)continue;trial.actions[j]=next;score(trial);'''
    new='''      int move=rng()%100;
      if(move<55&&(old.v||old.z)){int k=rng()%4;int*pos[]={&next.u,&next.v,&next.w,&next.z};*pos[k]=rng()%n;ok=normalize(next)&&legal(next,j);}
      else if(move<80&&(old.v||old.z)){if(rng()%2){next.u=rng()%n;next.v=rng()%n;}else{next.w=rng()%n;next.z=rng()%n;}ok=normalize(next)&&legal(next,j);}
      else if(move<95){next=chains[rng()%chains.size()].actions[j];ok=legal(next,j);}
      else if(rng()%20==0){next={};ok=legal(next,j);}else{next=random_action(j);ok=true;}
      proposals++;if(!ok)continue;trial.actions[j]=next;score(trial,j);'''
    assert old in s;s=s.replace(old,new)
    s=s.replace('if(bestmatches==total){status="SAT";reason="COMPLETE_LEGAL_KEY_AND_EMISSION_REPLAY";keys.push_back(J{{"T",table(best)},{"q",best.naming},{"plaintext",pt}});}', 'if(solved){status="SAT";reason="COMPLETE_KEY_FULL_BODY_DECODE_AND_REPLAY";keys.push_back(witness);}')
    return s
def build():
    clock('local_route_build',True);p=ROOT/'scripts/tk1234_localanneal.cpp';p.write_text(source());cmd=['clang++','-std=c++17','-O3','-DNDEBUG','-I',str(G/'include'),str(p),'-o',str(G/'localanneal')];tick=time.monotonic();subprocess.run(cmd,check=True,timeout=120);dump('BUILD_LOCAL_ANNEAL1234',dict(utc=utc(),seconds=time.monotonic()-tick,command=cmd,source=pin(p),binary=pin(G/'localanneal'),base=pin(ROOT/'scripts/tk1234_anneal.cpp'),model='Same legal TC2; local same-glyph routes are objective guidance only. Source after first missing character is inferred by a complete-key decode, with no guessed release letters.'))
if __name__=='__main__':build()
