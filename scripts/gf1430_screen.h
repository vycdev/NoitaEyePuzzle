// Included inside the step 1428 Solver. The L1249 catalogue uses the same
// permutation, composition and indexed row-support propagators.
bool gf_narrow=false;
string gf_screen_mode, gf_answer_path;

struct GfRun { int body, begin, end; };
struct GfRank { int raw=0, surviving=0; };
struct GfPath {
 vector<int> letters;
 int context;
 double score, bound;
};
struct GfEarlier {
 bool operator()(const GfPath& a, const GfPath& b) const {
  if(a.bound!=b.bound)return a.bound<b.bound;
  return a.letters>b.letters;
 }
};

vector<GfRun> gf_runs() const {
 vector<GfRun> result;
 for(int b=0;b<int(knowntext.size());++b){
  const auto& row=knowntext[b];
  for(int t=0;t<int(row.size());){
   if(row[t]>=0){++t;continue;}
   int begin=t;
   while(t<int(row.size())&&row[t]<0)++t;
   if(begin>0&&t<int(row.size()))result.push_back({b,begin,t});
  }
 }
 return result;
}

vector<vector<int>> gf_answer() const {
 ifstream in(gf_answer_path);
 auto text=knowntext;
 for(auto& row:text)for(int& x:row){
  in>>x;
  if(!in||x<0||x>=a)throw runtime_error("invalid practice answer");
 }
 return text;
}

vector<GfPath> gf_best(const GfRun& run) {
 // R2's frozen order-4 table. The known left flank seeds the context and
 // predictions for the known right flank contribute to the filling's score.
 constexpr int alphabet=27, contexts=27*27*27;
 const array<int,4> offsets{0,27,27+27*27,27+27*27+contexts};
 const auto& row=knowntext[run.body];
 int left=run.begin, right=run.end;
 while(left>0&&run.begin-left<3&&row[left-1]>=0)--left;
 while(right<int(row.size())&&right-run.end<3&&row[right]>=0)++right;
 int old_context=0;
 for(int t=left;t<run.begin;++t)old_context=old_context*alphabet+row[t];
 auto score=[&](int pos,int context,int x){
  return ::lp[offsets[min(pos-left,3)]+context*alphabet+x];
 };
 auto update=[](int context,int x){return (context*alphabet+x)%contexts;};
 const int length=run.end-run.begin;
 vector<vector<double>> memo(length+1,vector<double>(contexts,numeric_limits<double>::quiet_NaN()));
 function<double(int,int)> best=[&](int depth,int context){
  double& saved=memo[depth][context];
  if(!isnan(saved))return saved;
  if(elapsed()>=cap)throw Stop();
  if(depth==length){
   double value=0;
   for(int t=run.end;t<right;++t){
    value+=score(t,context,row[t]);context=update(context,row[t]);
   }
   return saved=value;
  }
  double value=-numeric_limits<double>::infinity();
  for(int x=0;x<a;++x)
   value=max(value,score(run.begin+depth,context,x)+best(depth+1,update(context,x)));
  return saved=value;
 };
 priority_queue<GfPath,vector<GfPath>,GfEarlier> pending;
 vector<GfPath> ranked;
 pending.push({{},old_context,0,best(0,old_context)});
 while(!pending.empty()&&ranked.size()<2000){
  if(elapsed()>=cap)throw Stop();
  GfPath parent=pending.top();pending.pop();
  int depth=int(parent.letters.size());
  if(depth==length){ranked.push_back(move(parent));continue;}
  for(int x=0;x<a;++x){
   auto child=parent;
   child.letters.push_back(x);
   child.score+=score(run.begin+depth,parent.context,x);
   child.context=update(parent.context,x);
   child.bound=child.score+best(depth+1,child.context);
   pending.push(move(child));
  }
 }
 return ranked;
}

bool gf_try(int b,int offset,int x,vector<pair<int,int>>& added) {
 const int table=vf_decks[b][offset], card=fullcipher[b][offset];
 if(!reduce(ix(table,card,true),Mask(1)<<readers[x]))return false;
 if(offset+1<int(fullcipher[b].size())){
  const int next=vf_decks[b][offset+1];
  for(int id:adj[table]){
   auto& edge=links[id];
   if(edge.b!=table||edge.c!=next||edge.f>=0)continue;
   edge.f=x;adj[x].push_back(id);added.emplace_back(id,x);
   schedule(int(adj.size())+id);
   break;
  }
 }
 return propagate();
}

void gf_restore(size_t mark,const vector<pair<int,int>>& added){
 undo(mark);
 for(auto it=added.rbegin();it!=added.rend();++it){
  auto [id,x]=*it;
  if(adj[x].back()!=id)throw runtime_error("practice gap link unwind order");
  adj[x].pop_back();links[id].f=-1;
 }
}

void gf_screen(){
 vf_prepare();
 if(!propagate())throw runtime_error("practice root contradiction");
 trail.clear();
 const auto answer=gf_answer();
 ofstream data(out);
 data.precision(17);
 if(gf_screen_mode=="gaps"){
  for(const auto& run:gf_runs()){
   int accepted=0,raw=0;
   for(const auto& path:gf_best(run)){
    size_t mark=trail.size();
    vector<pair<int,int>> added;
    bool live=true;
    for(int t=run.begin;t<run.end&&live;++t)
     live=gf_try(run.body,t,path.letters[t-run.begin],added);
    gf_restore(mark,added);
    ++raw;if(live)++accepted;
    data<<run.body<<'\t'<<run.begin<<'\t'<<run.end<<'\t'<<raw<<'\t'
        <<(live?accepted:0)<<'\t'<<path.bound<<'\t';
    for(int x:path.letters)data<<char('a'+x);
    data<<'\n';
   }
  }
 }else{
  // Step 1428's left-only S score, chronological prefix closure and reader
  // traversal tie break. Follow the planted answer only after ranking.
  if(!vf_close())throw runtime_error("practice root prefix contradiction");
  for(int id=vf_pending();id>=0;id=vf_pending()){
   if(elapsed()>=cap)throw Stop();
   const auto& emission=vf_hidden[id];
   const int true_letter=answer[emission.body][emission.offset];
   int raw=0,surviving=0;
   GfRank planted;
   size_t mark=trail.size(), history=vf_history.size();
   for(const auto& candidate:vf_candidates(id)){
    bool live=vf_confirm(id,candidate.letter)&&vf_close();
    ++raw;if(live)++surviving;
    if(candidate.letter==true_letter)planted={raw,live?surviving:0};
    undo(mark);vf_unwind(history);
   }
   if(!planted.surviving||!vf_confirm(id,true_letter)||!vf_close())
    throw runtime_error("true practice letter did not survive exact propagation");
   data<<emission.body<<'\t'<<emission.offset<<'\t'<<planted.raw<<'\t'
       <<planted.surviving<<'\t'<<raw<<'\t'<<surviving<<'\n';
   trail.clear();
  }
  if(vf_text!=answer)throw runtime_error("practice prefix closure disagrees with supplied answer");
 }
 if(!data)throw runtime_error("could not write practice ranks");
}
