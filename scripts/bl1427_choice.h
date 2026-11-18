// Included inside Solver. Both arms still use the original exact propagation.
bool bl_walk=false;
int bl_order=0;

int bl_split(int cell){
 const int row=cell/(2*n), r=cell%n;
 const bool inverse=cell%(2*n)>=n;
 const int baseline=inverse?(r+n-1)%n:(r+1)%n;
 Mask opts=d[cell];
 return row<a&&support<n&&(opts&(Mask(1)<<baseline))?baseline:bit(opts);
}

void bl_keep_planted(Frontier& frontier){
 if(!bl_walk)return;
 int retained=0;
 for(auto it=frontier.begin();it!=frontier.end();){
  if((*it)->truth){++retained;++it;}
  else it=frontier.erase(it);
 }
 if(retained!=1)throw runtime_error("the branch lost the planted witness");
}

struct BlDecision{
 int cell,rows,gap,hits,choices;
};

struct BlProbe{
 int arms=0,gain=0;
};

BlProbe bl_probe(int cell,int parent_decided){
 int y=bl_split(cell);
 size_t mark=trail.size();
 BlProbe result;
 for(Mask allowed:{Mask(1)<<y,full&~(Mask(1)<<y)}){
  if(reduce(cell,allowed)&&propagate()){
   auto text=partial();
   if(!text.bad){
    ++result.arms;
    result.gain+=text.decided-parent_decided;
   }
  }
  undo(mark);
 }
 return result;
}

int bl_choice(int fallback,int parent_decided){
 vector<BlBlocker> blockers;
 auto text=partial(&blockers);
 if(text.bad)return fallback;
 map<int,pair<int,int>> targets;
 for(const auto& blocker:blockers){
  auto [it,inserted]=targets.emplace(blocker.cell,make_pair(blocker.gap,0));
  it->second.first=min(it->second.first,blocker.gap);
  ++it->second.second;
 }
 if(bl_order==2){
  // Include the tightest forward position of every unresolved row or name table.
  for(int row=1;row<=a;++row){
   int best=-1,count=n+1;
   for(int r=0;r<n;++r){
    int cell=ix(row,r),options=pc(d[cell]);
    if(options>1&&options<count){best=cell;count=options;}
   }
   if(best>=0)targets.emplace(best,make_pair(INT32_MAX,0));
  }
 }
 if(targets.empty())return fallback;
 vector<int> counts(a,-1);
 vector<BlDecision> decisions;
 for(const auto& [cell,impact]:targets){
  int row=cell/(2*n),options=pc(d[cell]);
  if(row<a&&counts[row]<0&&bl_order!=3)counts[row]=legalcount(row);
  // The name table has no move catalogue. Its candidate values are its rows here.
  int row_count=(row==a||bl_order==3)?options:counts[row];
  decisions.push_back({cell,row_count,impact.first,impact.second,options});
 }
 auto tight=[](const BlDecision& x){
  return make_tuple(x.rows,x.choices,x.gap,-x.hits,x.cell);
 };
 if(bl_order==3){
  auto near=[](const BlDecision& x){return make_tuple(x.gap,x.choices,-x.hits,x.cell);};
  return min_element(decisions.begin(),decisions.end(),[&](const auto& x,const auto& y){
   return near(x)<near(y);
  })->cell;
 }
 sort(decisions.begin(),decisions.end(),[&](const auto& x,const auto& y){return tight(x)<tight(y);});
 int best=decisions.front().cell;
 BlProbe best_probe;
 for(const auto& candidate:decisions){
  if(elapsed()>=cap)throw Stop();
  BlProbe probe=bl_probe(candidate.cell,parent_decided);
  if(probe.arms==0)return candidate.cell;
  if(bl_order==2){
   if(probe.arms==1)return candidate.cell;
  }else if(best_probe.arms==0||probe.gain*best_probe.arms>best_probe.gain*probe.arms){
   best=candidate.cell;
   best_probe=probe;
  }
 }
 return best;
}
