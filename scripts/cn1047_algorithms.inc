// Both search arms explore only the physical CL puzzle model. Scores guide
// search; emit() still checks all messages by a separate destination replay.
int naming_algorithm=0,replica_count=12;bool exchanges_on=true;
uint64_t exchange_trials=0,exchange_accepts=0,beam_expansions=0,beam_pruned=0,beam_restarts=0,forced_guard_failures=0;
int initial_forced=0,best_named=0;double last_improvement_seconds=0;
vector<array<int,4>> progress; // evaluations, depth, named-card count, elapsed ms
bool root_guard(const State&s){
 for(int b=0;b<B;b++){
  int deck[NN];iota(deck,deck+N,0);
  for(int t=0;t<(int)crib[b].size();t++){
   int a=crib[b][t],y=ct[b][t];if(s.q[y]!=deck[readers[a]]){forced_guard_failures++;return false;}
   int next[NN];for(int p=0;p<N;p++)next[p]=deck[pull[a][w[a%4]][p]];copy(next,next+N,deck);
  }
 }return true;
}
void remember(const Evaluation&v,const int*q,int named){
 if(v.fitness>best_fitness){
  best_fitness=v.fitness;best_logp=v.lp;best_depth=v.depth;best_named=named;
  if(q)copy(q,q+N,preferred);have_preferred=q!=nullptr;last_improvement_seconds=seconds();
  if(progress.size()<2000)progress.push_back({(int)min<uint64_t>(anneal_evaluations,2000000000),v.depth,named,(int)(1000*seconds())});
 }
}
void rex(const State&root){
 if(replica_count==1&&!exchanges_on){anneal(root);return;}
 double began=seconds();vector<int>labels,sites;
 for(int y=0;y<N;y++)if(root.q[y]<0)labels.push_back(y);
 for(int p=0;p<N;p++)if(root.iq[p]<0)sites.push_back(p);
 struct Replica{array<int,NN>q;Evaluation value;double temperature;uint64_t evaluations=0;};
 vector<Replica>rep(replica_count);uniform_real_distribution<double>unit(0,1);
 for(int r=0;r<replica_count;r++){
  copy(root.q,root.q+N,rep[r].q.begin());shuffle(sites.begin(),sites.end(),rng);
  for(int j=0;j<(int)labels.size();j++)rep[r].q[labels[j]]=sites[j];
  rep[r].temperature=.4*pow(30.,double(r)/max(1,replica_count-1));
  rep[r].value=evaluate(root,rep[r].q.data());rep[r].evaluations++;
  remember(rep[r].value,rep[r].q.data(),N);
 }
 for(uint64_t sweep=0;seconds()<anneal_stop&&!limited;sweep++){
  if(labels.size()<2)break;
  for(auto&r:rep){
   if(limited||seconds()>=anneal_stop)break;
   int x=labels[rng()%labels.size()],y=labels[rng()%labels.size()];if(x==y)continue;
   swap(r.q[x],r.q[y]);auto proposal=evaluate(root,r.q.data());r.evaluations++;
   if(proposal.fitness>=r.value.fitness||log(max(unit(rng),1e-300))<(proposal.fitness-r.value.fitness)/r.temperature){r.value=proposal;anneal_accepted++;}else swap(r.q[x],r.q[y]);
   remember(r.value,r.q.data(),N);
   if(r.evaluations%100000==0){
    shuffle(sites.begin(),sites.end(),rng);for(int j=0;j<(int)labels.size();j++)r.q[labels[j]]=sites[j];
    r.value=evaluate(root,r.q.data());r.evaluations++;anneal_restarts++;remember(r.value,r.q.data(),N);
   }
  }
  if(exchanges_on&&sweep%32==31)for(int r=(sweep/32)%2;r+1<replica_count;r+=2){
   exchange_trials++;double logratio=(1/rep[r].temperature-1/rep[r+1].temperature)*(rep[r+1].value.fitness-rep[r].value.fitness);
   if(log(max(unit(rng),1e-300))<min(0.,logratio)){swap(rep[r].q,rep[r+1].q);swap(rep[r].value,rep[r+1].value);exchange_accepts++;}
  }
 }
 anneal_seconds+=seconds()-began;
}
struct BeamNode{State state;Evaluation value;int y=-1;vector<int>sites;double priority=0;uint64_t serial=0;};
// Propagate every named card, intersect shared frontiers, and bind singleton
// domains. No language-based rejection is used in this exact physical closure.
bool close_beam(BeamNode&node){
 auto&s=node.state;bool changed=true;
 while(changed){
  changed=false;
  for(int b=0;b<B;b++)while(s.t[b]<(int)ct[b].size()){
   int y=ct[b][s.t[b]],p=s.q[y];if(p<0)break;
   int pos=0;while(pos<N&&s.d[b][pos]!=p)pos++;
   if(pos>=N||letter_at[pos]<0)return false;int a=letter_at[pos];
   if(s.t[b]<(int)crib[b].size()&&crib[b][s.t[b]]!=a)return false;
   advance(s,b,a);changed=true;
  }
  bool seen[NN]={};int bestcount=N+1,bestocc=-1;node.y=-1;node.sites.clear();
  for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size()){
   int y=ct[b][s.t[b]];if(seen[y])continue;seen[y]=true;
   bool allowed[NN];fill(allowed,allowed+N,true);int occ=0;
   for(int c=0;c<B;c++)if(s.t[c]<(int)ct[c].size()&&ct[c][s.t[c]]==y){
    bool here[NN]={};occ++;
    for(int a=0;a<A;a++)if(s.t[c]>=(int)crib[c].size()||crib[c][s.t[c]]==a){int p=s.d[c][readers[a]];if(s.iq[p]<0)here[p]=true;}
    for(int p=0;p<N;p++)allowed[p]=allowed[p]&&here[p];
   }
   vector<int>choices;for(int p=0;p<N;p++)if(allowed[p])choices.push_back(p);
   if(choices.empty())return false;
   if((int)choices.size()<bestcount||((int)choices.size()==bestcount&&occ>bestocc)){bestcount=choices.size();bestocc=occ;node.y=y;node.sites=choices;}
  }
  if(node.y>=0&&node.sites.size()==1){if(!bind(s,node.y,node.sites[0]))return false;changed=true;}
 }
 node.value={};node.value.full=node.y<0;
 for(int b=0;b<B;b++){
  uint64_t ctx=0;int h=0;
  for(int t=0;t<s.t[b];t++){int a=s.text[b][t],n=min(h+1,5);node.value.lp+=language.empty()?-log((double)A):language[offsets[n]+ctx*A+a];ctx=(ctx*A+a)%powers[4];h=min(4,h+1);}
  node.value.depth+=s.t[b];
 }
 node.value.fitness=6*node.value.depth+node.value.lp;language_evaluations++;
 int named=0;for(int y=0;y<N;y++)named+=s.q[y]>=0;
 remember(node.value,nullptr,named);
 if(node.value.full)emit(s);
 return true;
}
void naming_beam(const State&root,bool complete=false){
 double began=seconds();uint64_t serial=0;uniform_real_distribution<double>unit(0,1);
 const int widths[]={256,1024,4096,4096};const double jitter[]={0.,.5,1.,2.};
 for(int restart=0;seconds()<anneal_stop&&!limited;restart++){
  beam_restarts++;int width=complete?1000000:widths[restart%4];double noise=complete?0.:jitter[restart%4];
  BeamNode first;first.state=root;if(!close_beam(first)||limited)break;vector<BeamNode>beam{first};
  for(int layer=0;layer<N&&!beam.empty()&&seconds()<anneal_stop&&!limited;layer++){
   vector<BeamNode>next;next.reserve(min<size_t>(size_t(width)*A,100000));
   for(const auto&node:beam){
    if(node.y<0)continue;
    for(int p:node.sites){
     if((beam_expansions++&255)==0&&seconds()>=anneal_stop)break;
     BeamNode child;child.state=node.state;child.serial=serial++;
     if(fault==11&&p==node.sites[0])continue;
     if(!bind(child.state,node.y,p)||!close_beam(child))continue;
     if(limited)break;
     if(child.y>=0){child.priority=child.value.fitness-noise*log(-log(max(1e-12,unit(rng))));next.push_back(move(child));}
    }
    if(limited||seconds()>=anneal_stop)break;
   }
   auto better=[](const BeamNode&a,const BeamNode&b){return a.priority>b.priority||(a.priority==b.priority&&a.serial<b.serial);};
   if(next.size()>(size_t)width){beam_pruned+=next.size()-width;nth_element(next.begin(),next.begin()+width,next.end(),better);next.resize(width);}
   sort(next.begin(),next.end(),better);beam=move(next);
  }
  if(complete)break;
 }
 anneal_seconds+=seconds()-began;
}
void stronger_naming(State root){
 if(fault==10)for(int y=0;y<N;y++)if(root.q[y]>=0){root.iq[root.q[y]]=-1;root.q[y]=-1;break;}
 if(!root_guard(root))return;
 initial_forced=0;for(int y=0;y<N;y++)initial_forced+=root.q[y]>=0;
 if(naming_algorithm==1)rex(root);else naming_beam(root,mode==1);
}
