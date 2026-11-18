// Inside Solver. Only a cursor's next child is in the frontier. Its score
// credits explicit emissions; any additional forced progress is known on pop.
struct WlWord {int id;double score;};
using WlOrder=vector<vector<WlWord>>;
map<pair<string,int>,WlOrder> wl_word_orders;
uint64_t wl_popped=0,wl_word_pops=0,wl_rejected=0,wl_explicit=0,wl_snapshots=0,wl_prefix_hits=0;
int wl_deepest_expanded=0;

struct WlStream {
 State parent;
 string stem;
 int previous=-1,body=-1,offset=0,remaining=0,trie_root=-1;
 vector<size_t> word_heads;
 vector<pair<double,int>> letters;
 set<int> contradicted_prefixes;
 size_t letter_head=0;
};
struct WlItem {
 State state;
 shared_ptr<WlStream> stream;
 WlWord choice;
 int length,group;
 double priority;
 int decided,depth;
 uint64_t serial;
};
struct WlLess {
 bool operator()(const WlItem& x,const WlItem& y)const {
  return make_tuple(x.priority,x.decided,x.depth,UINT64_MAX-x.serial)<
         make_tuple(y.priority,y.decided,y.depth,UINT64_MAX-y.serial);
 }
};

const WlOrder& wl_word_order(const string& stem,int previous){
 const auto key=make_pair(stem,previous);
 auto existing=wl_word_orders.find(key);
 if(existing!=wl_word_orders.end())return existing->second;
 if(wl_word_orders.size()>=256)wl_word_orders.clear();
 auto& groups=wl_word_orders[key];
 int node=wf_model.prefix(stem);
 if(node<0)return groups;
 const double mass=wf_model.denominator(node,previous,stem);
 vector<pair<int,size_t>> pending{{node,0}};
 while(!pending.empty()){
  auto [cursor,length]=pending.back();pending.pop_back();
  const auto& entry=wf_model.trie[cursor];
  if(entry.terminal>=0){
   if(groups.size()<=length)groups.resize(length+1);
   groups[length].push_back({entry.terminal,wf_model.logword(entry.terminal,previous,mass)});
  }
  for(int x=0;x<min(a,26);++x)
   if(entry.child[x])pending.emplace_back(entry.child[x],length+1);
 }
 for(auto& group:groups)sort(group.begin(),group.end(),[&](const WlWord& x,const WlWord& y){
  if(x.score!=y.score)return x.score>y.score;
  return wf_model.words[x.id]<wf_model.words[y.id];
 });
 return groups;
}

double wl_priority(double sum,int letters,int decided) const{
 return (letters?sum/letters:-3.5)+1.5*decided/max(size_t(1),vf_hidden.size());
}

optional<WlItem> wl_next(const shared_ptr<WlStream>& stream,uint64_t serial){
 const auto& s=*stream;
 const auto& parent=*s.parent;
 optional<WlItem> best;
 auto consider=[&](WlWord word,int length,int group){
  int decided=parent.decided+length;
  double score=wl_priority(parent.wf_sum+word.score,parent.wf_letters+length,decided);
  WlItem item{s.parent,stream,word,length,group,score,decided,parent.depth+1,serial};
  if(!best||WlLess{}(*best,item))best=item;
 };
 // All candidates in a length group have the same normalized denominator
 // and progress. Its highest model score is therefore its best queue entry.
 if(!s.word_heads.empty()){
  const auto& groups=wl_word_order(s.stem,s.previous);
  for(size_t g=0;g<s.word_heads.size();++g){
   if(s.word_heads[g]>=groups[g].size())continue;
   int length=g;
   if(length<s.remaining){
    if(wf_space()<0)continue;
    ++length;
   }
   if(length>0)consider(groups[g][s.word_heads[g]],length,g);
  }
 }
 // Word candidates keep precedence on exact queue ties. In each group
 // spellings or fallback letters are ordered lexically on model-score ties.
 if(s.letter_head<s.letters.size()){
  auto [score,x]=s.letters[s.letter_head];consider({x,score},1,-1);
 }
 if(best){
  if(best->group>=0)++stream->word_heads[best->group];
  else ++stream->letter_head;
 }
 return best;
}

bool wl_emit(const WlItem& item,int& fallback){
 auto& stream=*item.stream;
 const int body=stream.body;
 if(item.group>=0){
  const auto& word=wf_model.words[item.choice.id];
  // Only a previously popped child can have proved one of these prefixes
  // contradictory at this parent. Cache emission failures, never closure.
  int node=stream.trie_root;
  for(size_t i=stream.stem.size();i<word.size();++i){
   node=wf_model.trie[node].child[word[i]-'a'];
   if(stream.contradicted_prefixes.count(node)){++wl_prefix_hits;return false;}
  }
  node=stream.trie_root;
  for(size_t i=stream.stem.size();i<word.size();++i){
   const int x=word[i]-'a';
   node=wf_model.trie[node].child[x];
   if(!wf_step(body,x)){stream.contradicted_prefixes.insert(node);return false;}
  }
  if(item.length>item.group&&!wf_step(body,wf_space()))return false;
 }else{
  if(!wf_step(body,item.choice.id))return false;
  if(fallback<0)fallback=stream.offset;
 }
 return vf_close()&&wf_fallback_end(body,fallback);
}

shared_ptr<WlStream> wl_stream(int emission,int fallback){
 auto stream=make_shared<WlStream>();
 stream->body=vf_hidden[emission].body;
 stream->offset=vf_hidden[emission].offset;
 const auto body=stream->body,offset=stream->offset;
 stream->remaining=vf_body_steps[body].size()-vf_next[body];
 if(!wf_letter_only&&fallback<0){
  const auto context=wf_context(body,offset);
  stream->stem=context.stem;stream->previous=context.previous;
  stream->trie_root=wf_model.prefix(context.stem);
  const auto& groups=wl_word_order(context.stem,context.previous);
  stream->word_heads.resize(min(groups.size(),size_t(stream->remaining+1)));
 }
 const vector<int> left(vf_text[body].begin()+max(0,offset-3),vf_text[body].begin()+offset);
 for(int x=0;x<a;++x)stream->letters.emplace_back(letterlp(left,x)*1.4426950408889634-1,x);
 sort(stream->letters.begin(),stream->letters.end(),[](auto x,auto y){
  return x.first!=y.first?x.first>y.first:x.second<y.second;
 });
 return stream;
}

bool wl_truth_matches(const WlItem& item,const vector<int>& truth) const{
 const auto& s=*item.stream;
 if(item.group<0)return item.choice.id==truth[s.offset];
 const auto& word=wf_model.words[item.choice.id];
 return equal(word.begin()+s.stem.size(),word.end(),truth.begin()+s.offset,
              [](char ch,int value){return ch-'a'==value;})&&
        (item.length==item.group||truth[s.offset+item.group]==wf_space());
}

void wl_walk(){
 // Trace the revealed synthetic answer through the actual lazy stream.
 // Rank measurements use the separate 1431 exact child oracle.
 gf_answer_path=wf_answer_path;
 const auto truth=gf_answer();
 if(!propagate()||!vf_close())throw runtime_error("lazy planted path root contradiction");
 trail.clear();
 ofstream data(out);
 int fallback=-1,depth=0,letters=0;
 double sum=0;
 while(int emission=vf_pending()+1){
  auto stream=wl_stream(emission-1,fallback);
  stream->parent=make_shared<BeamState>();
  auto& parent=*stream->parent;
  parent.wf_sum=sum;parent.wf_letters=letters;parent.depth=depth;parent.decided=vf_history.size();
  optional<WlItem> fallback_item,planted;
  while(auto item=wl_next(stream,0)){
   if(elapsed()>=cap)throw Stop();
   if(!wl_truth_matches(*item,truth[stream->body]))continue;
   if(item->group>=0){planted=std::move(item);break;}
   fallback_item=std::move(item);
   // Inside a fallback token there cannot be a word completion in this stream.
   if(stream->word_heads.empty())break;
  }
  if(!planted)planted=std::move(fallback_item);
  if(!planted||!wl_emit(*planted,fallback))
   throw runtime_error("true practice child did not survive the lazy stream");
  ++depth;letters+=planted->length;sum+=planted->choice.score;
  data<<stream->body<<'\t'<<stream->offset<<'\t'<<planted->length<<'\t'
      <<(planted->group>=0)<<"\t0\t0\n";
  trail.clear();
 }
 if(vf_text!=truth||!data)throw runtime_error("incomplete lazy planted path");
}

void wl_metrics(){
 if(!wf_enabled)return;
 ofstream f(out+".lazy.json.tmp");
 f<<"{\"lazy\":"<<(wl_lazy?"true":"false")<<",\"popped_children\":"<<wl_popped
  <<",\"word_pops\":"<<wl_word_pops<<",\"rejected_children\":"<<wl_rejected
  <<",\"accepted_explicit_characters\":"<<wl_explicit
  <<",\"contradicted_prefix_hits\":"<<wl_prefix_hits
  <<",\"snapshots\":"<<wl_snapshots<<",\"deepest_expanded\":"<<wl_deepest_expanded
  <<",\"spill_capped\":"<<(wl_spill_capped?"true":"false")<<"}\n";
 f.close();rename((out+".lazy.json.tmp").c_str(),(out+".lazy.json").c_str());
}

void wl_best_first(){
 if(tracker||beam_width||!vf_enabled)throw runtime_error("lazy words require uncapped untracked value states");
 priority_queue<WlItem,vector<WlItem>,WlLess> frontier;
 Snapshots snapshots(out+".deferred",d.size(),false);
 State loaded;
 auto push=[&](WlItem item){
  frontier.push(std::move(item));++enqueued;frontier_peak=max(frontier_peak,frontier.size());
 };
 auto snapshot=[&](int depth,double sum,int letters,int fallback){
  auto st=make_shared<BeamState>();
  st->decided=vf_history.size();st->depth=depth;
  st->wf_sum=sum;st->wf_letters=letters;st->wf_fallback=fallback;
  st->priority=wl_priority(sum,letters,st->decided);st->vf_history=vf_history;
  snapshots.save(*st,d);
  ++wl_snapshots;ro_spilled_records=snapshots.records;ro_spilled_bytes=snapshots.spilled_bytes;
  return st;
 };
 auto release=[&](const State& st){
  if(st->spill_offset<0&&!st->domains.empty()){
   snapshots.in_memory-=snapshots.bytes;
   vector<Mask>().swap(st->domains);
  }
 };
 auto restore=[&](const State& st){
  if(loaded==st)return;
  snapshots.restore(*st,d,false);
  vf_unwind(0);
  for(auto [id,x]:st->vf_history)vf_attach(id,x);
  trail.clear();
  loaded=st;
 };
 auto ready=[&](const State& st){
  push({st,nullptr,{},0,-1,st->priority,st->decided,st->depth,enqueued});
 };
 if(vf_close())ready(snapshot(0,0,0,-1));
 while(!frontier.empty()){
  if(elapsed()>=cap)throw Stop();
  if(elapsed()-lastwrite>5)output();
  auto item=frontier.top();frontier.pop();
  restore(item.state);
  const auto& st=*item.state;
  int depth=st.depth,letters=st.wf_letters,fallback=st.wf_fallback;
  double sum=st.wf_sum;
  if(item.stream){
   auto sibling=wl_next(item.stream,enqueued);
   if(sibling)push(std::move(*sibling));
   else release(item.state);
   ++wl_popped;wl_word_pops+=item.group>=0;
   auto mark=wf_mark();
   if(!wl_emit(item,fallback)){
    ++wl_rejected;++fails;
    wf_restore(mark);
    continue;
   }
   loaded.reset();
   ++propagated_children;
   if(item.group>=0)++wf_words;else ++wf_letters;
   wl_explicit+=item.length;
   ++depth;letters+=item.length;sum+=item.choice.score;
  }else{
   release(item.state);
  }

  ++nodes;++expanded;maxdepth=max(maxdepth,depth);bestfixed=max(bestfixed,fixed());
  wf_deepest=max(wf_deepest,int(vf_history.size()));
  wl_deepest_expanded=wf_deepest;
  const int emission=vf_pending();
  if(emission>=0){
   ++branch_nodes;
   auto stream=wl_stream(emission,fallback);
   stream->parent=snapshot(depth,sum,letters,fallback);
   loaded=stream->parent;
   auto next=wl_next(stream,enqueued);
   if(!next)throw runtime_error("empty initial successor stream");
   push(std::move(*next));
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
    ++propagated_children;ready(snapshot(depth+1,sum,letters,-1));
   }else ++fails;
   wf_restore(mark);
  }
 }
 exhaustive=true;status=certificates?"ALL":"UNSAT";
}
