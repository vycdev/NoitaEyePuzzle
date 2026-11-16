// Complete seven-card puzzle oracle, including brute-force card namings.
#define main repair_main
#include "cr1327_search.cpp"
#undef main
vector<int> origins(const vector<Move>&moves){
 vector<vector<int>>decks(m,vector<int>(n));for(auto&d:decks)iota(d.begin(),d.end(),0);vector<int>out;
 for(auto z:events){auto&d=decks[z.b];out.push_back(d[rs[z.x]]);auto r=dense(moves[z.x]);vector<int>nd(n);for(int i=0;i<n;++i)nd[i]=d[(r[i]+1)%n];d=nd;}return out;
}
int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 assert(argc==5);load(argv[1]);assert(n==7&&a==3);auto truth=loadmoves(argv[2]);catalogue();auto start=Clock::now();
 vector<vector<int>>names;vector<int>q(n);iota(q.begin(),q.end(),0);do{names.push_back(q);}while(next_permutation(q.begin(),q.end()));
 long long tuples=0,zero=0,sat=0,naming_trials=0,culprit_checks=0,dependency_checks=0;auto moves=truth;
 for(auto p:cats[1])for(auto r:cats[2]){moves[1]=p;moves[2]=r;++tuples;auto e=evaluate(moves,1000000000,true);auto cards=origins(moves);
  int pairs=0,depth=events.size();for(int i=0;i<int(events.size());++i)for(int j=0;j<i;++j)if((cards[i]==cards[j]&&events[i].y!=events[j].y)||(cards[i]!=cards[j]&&events[i].y==events[j].y)){++pairs;depth=min(depth,i);}
  assert(pairs==e.conflicts&&depth==e.depth);zero+=e.conflicts==0;
  bool fits=false;for(const auto&nn:names){++naming_trials;bool good=true;for(int i=0;i<int(cards.size());++i)if(nn[cards[i]]!=events[i].y){good=false;break;}if(good){fits=true;break;}}
  sat+=fits;assert(fits==(e.conflicts==0));
  if(e.conflicts){uint32_t wrong=0;for(int j=1;j<a;++j)if(!same(moves[j],truth[j]))wrong|=uint32_t(1)<<j;assert(e.culprits&wrong);++culprit_checks;
   int ii=-1,jj=e.depth;for(int i=0;i<jj;++i)if(events[i].b==e.earlier.b&&events[i].t==e.earlier.t)ii=i;assert(ii>=0);
   // Every row whose replacement can affect either witness origin is reported.
   for(int j=1;j<a;++j){auto old=moves[j];for(auto replacement:cats[j]){moves[j]=replacement;auto alt=origins(moves);if(alt[ii]!=cards[ii]||alt[jj]!=cards[jj])assert(e.culprits&(uint32_t(1)<<j));++dependency_checks;}moves[j]=old;}
  }
 }
 ofstream f(argv[3]);f<<"{\"status\":\"PASS\",\"cards\":7,\"letters\":3,\"move_tuples\":"<<tuples<<",\"zero_conflict_tuples\":"<<zero<<",\"brute_naming_SAT_tuples\":"<<sat<<",\"naming_trials\":"<<naming_trials<<",\"culprit_checks\":"<<culprit_checks<<",\"actual_dependency_checks\":"<<dependency_checks<<",\"seconds\":"<<chrono::duration<double>(Clock::now()-start).count()<<'}';return 0;
}
