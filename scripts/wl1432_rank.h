// Diagnostic only. Count exactly the surviving edges ahead of the planted
// edge. A trie node can be skipped if no higher-scored edge descends from it.
void wl_count_ranks(){
 gf_answer_path=wf_answer_path;
 const auto truth=gf_answer();
 if(!propagate()||!vf_close())throw runtime_error("rank root contradiction");
 trail.clear();
 ofstream data(out);
 int fallback=-1;
 while(int emission=vf_pending()+1){
  const auto& target=vf_hidden[emission-1];
  const int body=target.body,offset=target.offset;
  vector<WfChoice> matching;
  wf_choices(body,fallback,&truth[body],[&](const WfChoice& child,int){
   if(wf_planted_child(body,offset,child,truth))matching.push_back(child);
  });
  auto planted=find_if(matching.begin(),matching.end(),[](const auto& child){return child.word;});
  if(planted==matching.end())planted=matching.begin();
  if(planted==matching.end())throw runtime_error("planted rank edge is missing");
  int rank=1;
  auto test=[&](const WfChoice& choice,int next_fallback){
   if(!wf_earlier(choice,*planted))throw runtime_error("rank filter admitted a lower edge");
   auto mark=wf_mark();
   rank+=vf_close()&&wf_fallback_end(body,next_fallback);
   wf_restore(mark);
  };
  if(fallback<0){
   const auto context=wf_context(body,offset);
   int root=wf_model.prefix(context.stem);
   if(root>=0){
    vector<unsigned char> eligible(wf_model.trie.size());
    const auto& groups=wl_word_order(context.stem,context.previous);
    int remaining=vf_body_steps[body].size()-vf_next[body];
    for(size_t length=0;length<groups.size()&&int(length)<=remaining;++length){
     bool space=int(length)<remaining;
     if((space&&wf_space()<0)||(!space&&length==0))continue;
     for(const auto& word:groups[length]){
      if(word.score<planted->score)break;
      const auto& spelling=wf_model.words[word.id];
      vector<int> explicit_letters;
      for(size_t i=context.stem.size();i<spelling.size();++i)
       explicit_letters.push_back(spelling[i]-'a');
      if(space)explicit_letters.push_back(wf_space());
      if(!wf_earlier(WfChoice{explicit_letters,word.score,true},*planted))continue;
      int node=root;
      eligible[node]|=1;
      for(size_t i=context.stem.size();i<spelling.size();++i){
       node=wf_model.trie[node].child[spelling[i]-'a'];
       eligible[node]|=1;
      }
      eligible[node]|=2;
     }
    }
    const double mass=wf_model.denominator(root,context.previous,context.stem);
    vector<int> emitted;
    wf_walk_words(body,root,context.previous,mass,emitted,nullptr,test,&eligible);
   }
  }
  const vector<int> left(vf_text[body].begin()+max(0,offset-3),vf_text[body].begin()+offset);
  for(int x=0;x<a;++x){
   WfChoice choice{{x},letterlp(left,x)*1.4426950408889634-1,false};
   if(!wf_earlier(choice,*planted))continue;
   auto mark=wf_mark();
   if(wf_step(body,x))test(choice,fallback<0?offset:fallback);
   wf_restore(mark);
  }
  for(int x:planted->letters)if(!wf_step(body,x))throw runtime_error("planted rank propagation failed");
  if(!planted->word&&fallback<0)fallback=offset;
  if(!vf_close()||!wf_fallback_end(body,fallback))throw runtime_error("planted rank closure failed");
  data<<body<<'\t'<<offset<<'\t'<<planted->letters.size()<<'\t'<<planted->word<<'\t'<<rank<<'\n';
  data.flush();
  trail.clear();
 }
 if(vf_text!=truth||!data)throw runtime_error("incomplete rank trace");
}
