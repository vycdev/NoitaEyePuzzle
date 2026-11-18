// Included inside Solver. Each word-trie arc uses the validated exact
// emission transition. A sibling fallback reads an out-of-lexicon token
// one letter at a time, preserving every legal plaintext.
WfModel wf_model;
bool wf_enabled=false,wf_letter_only=false,wf_rank=false;
string wf_answer_path;
uint64_t wf_words=0,wf_letters=0,wf_attempts=0,wf_trie_arcs=0;
int wf_deepest=0;

struct WfChoice {
 vector<int> letters;
 double score;
 bool word;
};
struct WfContext {
 string stem;
 int previous;
};
struct WfMark {size_t domains,emissions;};

WfMark wf_mark() const {return {trail.size(),vf_history.size()};}
void wf_restore(WfMark mark){undo(mark.domains);vf_unwind(mark.emissions);}
int wf_space() const {return a==27?26:-1;}
int wf_offset(int body) const {
 return vf_next[body]<vf_body_steps[body].size()
  ?vf_hidden[vf_body_steps[body][vf_next[body]]].offset:int(vf_text[body].size());
}
string wf_token(int body,int start,int end) const {
 string token;
 for(int t=start;t<end;++t)token+=char('a'+vf_text[body][t]);
 return token;
}
WfContext wf_context(int body,int offset) const {
 int start=offset;
 while(start>0&&vf_text[body][start-1]!=wf_space())--start;
 int end=start;
 while(end>0&&vf_text[body][end-1]==wf_space())--end;
 int previous=end;
 while(previous>0&&vf_text[body][previous-1]!=wf_space())--previous;
 return {wf_token(body,start,offset),wf_model.id(wf_token(body,previous,end))};
}
bool wf_step(int body,int x){
 if(vf_next[body]>=vf_body_steps[body].size())return false;
 const int emission=vf_body_steps[body][vf_next[body]];
 const int cell=vf_hidden[emission].cell;
 ++wf_attempts;
 return (d[cell]&(Mask(1)<<readers[x]))&&vf_confirm(emission,x);
}
bool wf_fallback_end(int body,int& start){
 // A dictionary spelling has a separate word child from the same parent.
 // Reject it here even if the separator was implied by prefix closure.
 if(start<0||wf_letter_only)return true;
 int offset=wf_offset(body),end=start;
 while(end<offset&&vf_text[body][end]!=wf_space())++end;
 if(end==offset&&offset<int(vf_text[body].size()))return true;
 int beginning=start;
 while(beginning>0&&vf_text[body][beginning-1]!=wf_space())--beginning;
 start=-1;
 return wf_model.id(wf_token(body,beginning,end))<0;
}

template<class Visit>
void wf_walk_words(int body,int node,int previous,double mass,vector<int>& letters,
                   const vector<int>* truth,Visit& visit){
 if(elapsed()>=cap)throw Stop();
 int offset=wf_offset(body),end=vf_text[body].size(),space=wf_space();
 int word=wf_model.trie[node].terminal;
 if(word>=0){
  double score=wf_model.logword(word,previous,mass);
  if(offset==end&&!letters.empty()){
   visit(WfChoice{letters,score,true},-1);
  }else if(offset<end&&space>=0&&(!truth||(*truth)[offset]==space)){
   auto mark=wf_mark();
   if(wf_step(body,space)){
    letters.push_back(space);
    visit(WfChoice{letters,score,true},-1);
    letters.pop_back();
   }
   wf_restore(mark);
  }
 }
 if(offset==end)return;
 for(int x=0;x<min(a,26);++x){
  int next=wf_model.trie[node].child[x];
  if(!next||(truth&&(*truth)[offset]!=x))continue;
  ++wf_trie_arcs;
  auto mark=wf_mark();
  if(wf_step(body,x)){
   letters.push_back(x);
   wf_walk_words(body,next,previous,mass,letters,truth,visit);
   letters.pop_back();
  }
  wf_restore(mark);
 }
}

template<class Accept>
void wf_choices(int body,int fallback,const vector<int>* truth,Accept accept){
 const int offset=wf_offset(body);
 auto visit=[&](const WfChoice& choice,int next_fallback){
  auto mark=wf_mark();
  if(vf_close()&&wf_fallback_end(body,next_fallback)){
   if(choice.word)++wf_words;else ++wf_letters;
   accept(choice,next_fallback);
  }
  wf_restore(mark);
 };
 if(!wf_letter_only&&fallback<0){
  auto context=wf_context(body,offset);
  int node=wf_model.prefix(context.stem);
  if(node>=0){
   double mass=wf_model.denominator(node,context.previous,context.stem);
   vector<int> letters;
   wf_walk_words(body,node,context.previous,mass,letters,truth,visit);
  }
 }
 vector<int> left(vf_text[body].begin()+max(0,offset-3),vf_text[body].begin()+offset);
 for(int x=0;x<a;++x){
  if(truth&&(*truth)[offset]!=x)continue;
  if(elapsed()>=cap)throw Stop();
  auto mark=wf_mark();
  if(wf_step(body,x)){
   double score=letterlp(left,x)*1.4426950408889634-1;
   visit(WfChoice{{x},score,false},fallback<0?offset:fallback);
  }
  wf_restore(mark);
 }
}

bool wf_planted_child(int body,int offset,const WfChoice& child,
                      const vector<vector<int>>& truth) const {
 const auto& row=truth[body];
 return equal(child.letters.begin(),child.letters.end(),row.begin()+offset)
     &&all_of(vf_history.begin(),vf_history.end(),[&](auto choice){
      const auto& target=vf_hidden[choice.first];
      return choice.second==truth[target.body][target.offset];
     });
}
static bool wf_earlier(const WfChoice& left,const WfChoice& right){
 if(left.score!=right.score)return left.score>right.score;
 if(left.word!=right.word)return left.word;
 return left.letters<right.letters;
}

void wf_walk(){
 gf_answer_path=wf_answer_path;
 const auto truth=gf_answer();
 if(!propagate()||!vf_close())throw runtime_error("planted path root contradiction");
 trail.clear();
 ofstream data(out);
 data.precision(17);
 int fallback=-1;
 while(int emission=vf_pending()+1){
  const auto& target=vf_hidden[emission-1];
  int body=target.body,offset=target.offset;
  vector<WfChoice> kept;
  vector<WfChoice> matches;
  wf_choices(body,fallback,wf_rank?nullptr:&truth[body],[&](const WfChoice& child,int){
   if(wf_rank)kept.push_back(child);
   if(wf_planted_child(body,offset,child,truth))matches.push_back(child);
  });
  // Prefer the full word edge to the first letter of an overlapping prefix.
  auto planted=find_if(matches.begin(),matches.end(),[](const auto& child){return child.word;});
  if(planted==matches.end())planted=matches.begin();
  if(planted==matches.end())throw runtime_error("planted tail left word tree");
  int rank=0;
  if(wf_rank){
   rank=1;
   for(const auto& child:kept)rank+=wf_earlier(child,*planted);
  }
  for(int x:planted->letters)if(!wf_step(body,x))throw runtime_error("planted child no longer propagates");
  if(!planted->word&&fallback<0)fallback=offset;
  if(!vf_close()||!wf_fallback_end(body,fallback))throw runtime_error("planted child fails closure");
  data<<body<<'\t'<<offset<<'\t'<<planted->letters.size()<<'\t'<<planted->word
      <<'\t'<<rank<<'\t'<<kept.size()<<'\n';
  trail.clear();
 }
 if(vf_text!=truth||!data)throw runtime_error("incomplete planted path");
}

void wf_metrics(){
 if(!wf_enabled)return;
 ofstream f(out+".word.json.tmp");
 f<<"{\"word_children\":"<<wf_words<<",\"letter_children\":"<<wf_letters
  <<",\"emission_attempts\":"<<wf_attempts<<",\"trie_arcs\":"<<wf_trie_arcs
  <<",\"deepest_hidden\":"<<wf_deepest<<",\"spill_bytes\":"<<ro_spilled_bytes<<"}\n";
 f.close();rename((out+".word.json.tmp").c_str(),(out+".word.json").c_str());
}
void wf_best_first(){
 if(tracker||beam_width||!vf_enabled)throw runtime_error("word search requires uncapped untracked value states");
 Frontier frontier;
 Snapshots snapshots(out+".deferred",d.size(),false);
 int unknown=vf_hidden.size();
 auto enqueue=[&](int depth,double sum,int letters,int fallback){
  auto st=make_shared<BeamState>();
  st->decided=vf_history.size();
  wf_deepest=max(wf_deepest,st->decided);
  st->depth=depth;st->serial=enqueued++;
  st->wf_sum=sum;st->wf_letters=letters;st->wf_fallback=fallback;
  st->priority=(letters?sum/letters:-3.5)+1.5*st->decided/max(1,unknown);
  st->vf_history=vf_history;
  snapshots.save(*st,d);
  ro_spilled_records=snapshots.records;ro_spilled_bytes=snapshots.spilled_bytes;
  frontier.insert(move(st));frontier_peak=max(frontier_peak,frontier.size());
 };
 if(vf_close())enqueue(0,0,0,-1);
 while(!frontier.empty()){
  if(elapsed()>=cap)throw Stop();
  if(elapsed()-lastwrite>5)output();
  auto last=prev(frontier.end());
  auto st=*last;frontier.erase(last);
  snapshots.restore(*st,d);
  vf_unwind(0);
  for(auto [id,x]:st->vf_history)vf_attach(id,x);
  trail.clear();
  ++nodes;++expanded;maxdepth=max(maxdepth,st->depth);bestfixed=max(bestfixed,fixed());
  const int emission=vf_pending();
  if(emission>=0){
   const int body=vf_hidden[emission].body;
   ++branch_nodes;
   wf_choices(body,st->wf_fallback,nullptr,[&](const WfChoice& choice,int fallback){
    ++propagated_children;
    enqueue(st->depth+1,st->wf_sum+choice.score,st->wf_letters+choice.letters.size(),fallback);
   });
   continue;
  }
  if(!all_keys&&seen_text.count(packed(vf_text))){++partial_text_revisits;continue;}
  int cell=ro_all_key_cell();
  if(cell<0){leaf();continue;}
  if(!all_keys){
   vector<vector<int>> traced;
   if(trace(traced)==-1&&traced==vf_text&&all_of(d.begin()+ix(a,0),d.begin()+ix(a,0)+n,
                                               [](Mask mask){return pc(mask)==1;})){
    leaf(canonical());
    if(seen_text.count(packed(vf_text)))continue;
   }
  }
  ++branch_nodes;
  auto mark=wf_mark();
  Mask first=Mask(1)<<bl_split(cell);
  for(Mask permitted:{first,full&~first}){
   if(reduce(cell,permitted)&&propagate()){
    ++propagated_children;enqueue(st->depth+1,st->wf_sum,st->wf_letters,-1);
   }else ++fails;
   wf_restore(mark);
  }
 }
 exhaustive=true;status=certificates?"ALL":"UNSAT";
}
