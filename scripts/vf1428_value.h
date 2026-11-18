// Included inside Solver. A deck table maps each position to its card at a
// specific emission. Set an inverse cell to a reader to require a letter there.
bool vf_enabled=false;
struct VfEmission{int body, offset, cell, edge;};
vector<VfEmission> vf_hidden;
vector<vector<int>> vf_decks, vf_body_steps, vf_text;
vector<size_t> vf_next;
vector<pair<int,int>> vf_history;

void vf_prepare(){
 if(!vf_enabled)return;
 if(!wide_moves||beam_width||fair||rowcomplete||ro_depth_order||bl_order||use_dfs)
  throw runtime_error("value decisions require the exact W4 best-first search");
 const int old_tables=adj.size();
 const int old_edges=links.size();
 map<pair<int,int>,int> known_edges;
 for(const auto& link:links)known_edges.emplace(make_pair(link.b,link.f),link.c);
 // Existing observations have already narrowed the root. Requeue the original
 // propagators after adding tables, since link queue IDs depend on table count.
 clearq();
 vf_text=knowntext;
 vf_next.resize(knowntext.size());
 vf_body_steps.resize(knowntext.size());
 vf_decks.resize(knowntext.size());
 vector<pair<int,Mask>> observations;
 Mask reader_positions=0;
 for(int r:readers)reader_positions|=Mask(1)<<r;
 for(size_t b=0;b<knowntext.size();++b){
  int table=a;
  for(size_t t=0;t<knowntext[b].size();++t){
   vf_decks[b].push_back(table);
   int x=knowntext[b][t],card=fullcipher[b][t],cell=ix(table,card,true);
   int next=-1,edge=-1;
   if(t+1<knowntext[b].size()){
    auto known=known_edges.find({table,x});
    if(known!=known_edges.end())next=known->second;
    else{
     next=adj.size();adj.emplace_back();
     edge=links.size();links.push_back({table,x,next});
     adj[table].push_back(edge);adj[next].push_back(edge);
     if(x>=0)adj[x].push_back(edge);
    }
   }
   if(x<0){
    vf_body_steps[b].push_back(vf_hidden.size());
    vf_hidden.push_back({int(b),int(t),cell,edge});
   }
   // The original graph has already applied all its known observations.
   if(x<0||table>=old_tables)
    observations.emplace_back(cell,x<0?reader_positions:Mask(1)<<readers[x]);
   table=next;
  }
 }
 d.resize(adj.size()*2*n,full);
 dirty.assign(adj.size()+links.size(),0);
 for(int p=0;p<old_tables;++p)schedule(p);
 for(int l=0;l<int(links.size());++l)if(l<old_edges||links[l].f>=0)schedule(adj.size()+l);
 for(auto [cell,positions]:observations)if(!reduce(cell,positions)){
  // Leave the conflicting queued table for the usual root UNSAT check.
  break;
 }
 if(tracker)vf_extend_tracker();
}

void vf_extend_tracker(){
 // The practice key is used only by the diagnostic path selector and logger.
 const size_t original=truthvals.size();
 truthvals.resize(d.size(),-1);
 for(size_t b=0;b<vf_decks.size();++b){
  vector<int> deck(n),next(n);
  for(int r=0;r<n;++r)deck[r]=truthvals[ix(a,r)];
  for(size_t t=0;t<vf_decks[b].size();++t){
   int table=vf_decks[b][t];
   for(int r=0;r<n;++r){
    int forward=ix(table,r),inverse=ix(table,deck[r],true);
    if(size_t(forward)<original&&truthvals[forward]!=deck[r])
     throw runtime_error("practice tracker disagrees with the original deck table");
    truthvals[forward]=deck[r];truthvals[inverse]=r;
   }
   int card=fullcipher[b][t];
   int x=::lookup[truthvals[ix(table,card,true)]];
   if(x<0||(knowntext[b][t]>=0&&knowntext[b][t]!=x))
    throw runtime_error("invalid synthetic practice tracker");
   for(int r=0;r<n;++r)next[r]=deck[truthvals[ix(x,r)]];
   deck.swap(next);
  }
 }
}

void vf_attach(int id,int x){
 const auto& emission=vf_hidden[id];
 if(vf_body_steps[emission.body][vf_next[emission.body]]!=id)
  throw runtime_error("value decisions must extend a message prefix");
 vf_text[emission.body][emission.offset]=x;
 ++vf_next[emission.body];
 vf_history.emplace_back(id,x);
 if(emission.edge>=0){
  links[emission.edge].f=x;
  adj[x].push_back(emission.edge);
 }
}

void vf_unwind(size_t mark){
 while(vf_history.size()>mark){
  auto [id,x]=vf_history.back();vf_history.pop_back();
  const auto& emission=vf_hidden[id];
  if(emission.edge>=0){
   if(adj[x].back()!=emission.edge)throw runtime_error("value link unwind order");
   adj[x].pop_back();links[emission.edge].f=-1;
  }
  vf_text[emission.body][emission.offset]=-1;
  --vf_next[emission.body];
 }
}

bool vf_confirm(int id,int x){
 const auto& emission=vf_hidden[id];
 if(!reduce(emission.cell,Mask(1)<<readers[x]))return false;
 vf_attach(id,x);
 if(emission.edge>=0)schedule(adj.size()+emission.edge);
 return propagate();
}

bool vf_close(){
 // If propagation leaves exactly one reader for an emission, its letter and
 // next deck transition are both forced. Keep closing such prefixes.
 size_t previous;
 do{
  previous=vf_history.size();
  for(size_t b=0;b<vf_next.size();++b){
   while(vf_next[b]<vf_body_steps[b].size()){
    int id=vf_body_steps[b][vf_next[b]],cell=vf_hidden[id].cell;
    Mask positions=d[cell];
    if(!positions)return false;
    if(pc(positions)!=1)break;
    int x=::lookup[bit(positions)];
    if(x<0||!vf_confirm(id,x))return false;
   }
  }
 }while(previous!=vf_history.size());
 return true;
}

int vf_pending(){
 for(size_t b=0;b<vf_next.size();++b)
  if(vf_next[b]<vf_body_steps[b].size())return vf_body_steps[b][vf_next[b]];
 return -1;
}

struct VfCandidate{int letter;double score;};
vector<VfCandidate> vf_candidates(int id){
 const auto& emission=vf_hidden[id];
 const auto& body=vf_text[emission.body];
 vector<int> context(body.begin()+max(0,emission.offset-4),body.begin()+emission.offset);
 vector<VfCandidate> result;
 for(Mask remaining=d[emission.cell];remaining;remaining&=remaining-1){
  int x=::lookup[bit(remaining)];
  if(x>=0)result.push_back({x,Sletter(context,x)});
 }
 stable_sort(result.begin(),result.end(),[](const auto& left,const auto& right){
  return left.score>right.score;
 });
 return result;
}

Partial vf_partial(){
 W4Clock clock(&partial_seconds);
 Partial outp;
 for(size_t b=0;b<vf_text.size();++b){
  vector<int> context;
  for(size_t t=0;t<vf_text[b].size()&&vf_text[b][t]>=0;++t){
   int x=vf_text[b][t];
   if(knowntext[b][t]<0){outp.sum+=Sletter(context,x);++outp.decided;}
   context.push_back(x);
  }
 }
 return outp;
}
