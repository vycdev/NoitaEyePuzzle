// Letter-by-letter opening growth for the Noita card puzzle. No evaluator input.
#define main prior_search_main
#include "rt1023_engine.cpp"
#undef main
#include <map>
#include <iomanip>
constexpr int DEPTH=40;
struct GrowthState {State s{};uint8_t letters[MM][DEPTH]{};};
struct Event {int pos;vector<int> bodies;};
struct Prefix {string code;array<array<uint8_t,DEPTH>,MM> text{};vector<uint16_t> words;double score=0;};
vector<array<array<uint8_t,NN>,NN>> actions;
uint64_t rootTests=0,parentTests=0,childrenTested=0;
void selectWord(int word){xword=word/A;kword=word%A;copy(&actions[word][0][0],&actions[word][0][0]+NN*NN,&act[0][0]);}
void advance(GrowthState&t,int j,int a){if(t.s.pos[j]<DEPTH)t.letters[j][t.s.pos[j]]=a;move(t.s,j,a);}
bool closure(GrowthState&t){
 bool changed=true;while(changed){changed=false;
  for(int j=M-1;j>=0;j--)while(t.s.pos[j]<lens[j]){
   int p=t.s.pos[j],g=ct[j][p],a=-1;
   if(p<plen[j]){a=cr[j][p];if(!place(t.s,g,t.s.deck[j][rd[a]]))return false;}
   else if(t.s.q[g]>=0){for(int b=0;b<A;b++)if(t.s.deck[j][rd[b]]==t.s.q[g]){a=b;break;}if(a<0)return false;}
   else break;advance(t,j,a);changed=true;
  }
 }return true;
}
vector<Event> schedule(int depth){
 vector<Event> ev;
 for(int p=0;p<depth;p++){
  vector<vector<int>> groups;
  for(int b=0;b<M;b++){
   int g=-1;for(int i=0;i<(int)groups.size();i++){
    int j=groups[i][0];bool equal=true;for(int z=0;z<=p;z++)if(ct[b][z]!=ct[j][z])equal=false;
    if(equal){g=i;break;}
   }
   if(g<0)groups.push_back({b});else groups[g].push_back(b);
  }
  for(auto group:groups)ev.push_back({p,group});
 }return ev;
}
double nextScore(const Prefix&p,const Event&e,int a){
 double score=p.score;
 for(int j:e.bodies){int n=min(5,e.pos+1);size_t idx=0;for(int k=e.pos-n+1;k<e.pos;k++)idx=idx*A+p.text[j][k];idx=idx*A+a;score+=lm.empty()?-log(double(A)):lm[offsets[n]+idx];}
 return score;
}
bool lessPrefix(const Prefix&a,const Prefix&b){if(a.score!=b.score)return a.score>b.score;return a.code<b.code;}
void describeStep(int step,const Event&e,const vector<Prefix>&front,uint64_t before,int completeDepth){
 cout<<"{\"type\":\"frontier\",\"step\":"<<step<<",\"position\":"<<e.pos<<",\"bodies\":[";
 for(int i=0;i<(int)e.bodies.size();i++)cout<<(i?",":"")<<e.bodies[i];
 cout<<"],\"complete_depth\":"<<completeDepth<<",\"candidates_before_trim\":"<<before<<",\"retained\":"<<front.size()<<",\"root_tests\":"<<rootTests<<",\"parent_tests\":"<<parentTests<<",\"seconds\":"<<elapsed()<<",\"prefixes\":[";
 for(int i=0;i<(int)front.size();i++){if(i)cout<<',';cout<<"[\""<<front[i].code<<"\","<<setprecision(12)<<front[i].score<<','<<front[i].words.size()<<']';}cout<<"]}\n"<<flush;
}
int main(int argc,char**argv){
 began=Clock::now();int width,depth,kind;
 if(!(cin>>N>>A>>M>>cap>>width>>depth>>kind))return 2;
 if(N>NN||A*2>N||M>MM||depth>DEPTH)return 3;
 fill(fixedQ,fixedQ+N,-1);
 for(int j=0;j<M;j++){cin>>lens[j]>>plen[j];ct[j].resize(lens[j]);cr[j].resize(plen[j]);for(int&v:ct[j])cin>>v;for(int&v:cr[j])cin>>v;}
 if(!cin)return 4;
 for(int a=0;a<A;a++)rd[a]=(N==83&&A==27)?3*a:N*a/A;
 powers[0]=1;size_t size=0;for(int n=1;n<=5;n++){powers[n]=powers[n-1]*A;offsets[n]=size;size+=powers[n];}
 if(argc>1&&string(argv[1])!="-"){ifstream f(argv[1],ios::binary);lm.resize(size);f.read((char*)lm.data(),size*sizeof(float));if(!f)return 5;}
 actions.resize(A*A);for(int x=0;x<A;x++)for(int k=0;k<A;k++){xword=x;kword=k;makeActions();copy(&act[0][0],&act[0][0]+NN*NN,&actions[x*A+k][0][0]);}
 if(kind==2){
  // Truth-conditioned power diagnostic; its text is never passed to growth.
  auto original=vector<vector<int>>(cr,cr+M);auto ev=schedule(depth);
  for(int length=0;length<=depth;length++){
   for(int j=0;j<M;j++)plen[j]=length;
   vector<int> words;for(int w=0;w<A*A;w++){selectWord(w);GrowthState t{};initialize(t.s);rootTests++;if(closure(t))words.push_back(w);}
   cout<<"{\"type\":\"true_curve\",\"length\":"<<length<<",\"legal_words\":[";for(int i=0;i<(int)words.size();i++)cout<<(i?",":"")<<words[i];cout<<"]}\n";
  }
  vector<int> checks;for(int z:{8,12,16,20,24})if(z<=depth)checks.push_back(z);
  for(int length:checks)for(auto e:ev)if(e.pos==length-1){
   for(int j=0;j<M;j++){plen[j]=length-1;cr[j]=original[j];}
   vector<int> counts(A);int parentCount=0;
   for(int w=0;w<A*A;w++){
    selectWord(w);GrowthState state{};initialize(state.s);rootTests++;if(!closure(state))continue;parentCount++;
    for(int a=0;a<A;a++){
     GrowthState t=state;bool good=true;
     for(int j:e.bodies){if(t.s.pos[j]>e.pos){if(t.letters[j][e.pos]!=a)good=false;}else if(t.s.pos[j]==e.pos){int g=ct[j][e.pos];if(!place(t.s,g,t.s.deck[j][rd[a]]))good=false;else advance(t,j,a);}else return 12;}
     rootTests++;if(good&&closure(t))counts[a]++;
    }
   }
   cout<<"{\"type\":\"extension\",\"length\":"<<length<<",\"bodies\":[";for(int i=0;i<(int)e.bodies.size();i++)cout<<(i?",":"")<<e.bodies[i];cout<<"],\"parent_words\":"<<parentCount<<",\"true_letter\":"<<original[e.bodies[0]][e.pos]<<",\"legal_words_per_letter\":[";for(int a=0;a<A;a++)cout<<(a?",":"")<<counts[a];cout<<"]}\n";
  }
  cout<<"{\"type\":\"summary\",\"status\":\"COMPLETE\",\"keys\":0,\"root_tests\":"<<rootTests<<",\"seconds\":"<<elapsed()<<"}\n";return 0;
 }
 if(kind==1){
  // Supplied-prefix legality diagnostic only: all keywords, no search or language.
  vector<int> words;for(int w=0;w<A*A;w++){selectWord(w);GrowthState t{};initialize(t.s);rootTests++;if(closure(t))words.push_back(w);}
  cout<<"{\"type\":\"summary\",\"status\":\"COMPLETE\",\"keys\":0,\"root_tests\":"<<rootTests<<",\"legal_words\":[";for(int i=0;i<(int)words.size();i++)cout<<(i?",":"")<<words[i];cout<<"],\"seconds\":"<<elapsed()<<"}\n";return 0;
 }
 vector<Event> events=schedule(depth);vector<Prefix> front(1);for(int w=0;w<A*A;w++)front[0].words.push_back(w);
 fill(plen,plen+M,0);for(int j=0;j<M;j++)cr[j].resize(depth);
 int completeDepth=0,steps=0;bool trimmed=false,capped=false;
 for(int step=0;step<(int)events.size();step++){
  auto e=events[step];vector<Prefix> next;
  for(const auto&p:front){
   vector<Prefix> child(A);for(int a=0;a<A;a++){child[a].code=p.code+char('A'+a);child[a].text=p.text;child[a].score=nextScore(p,e,a);for(int j:e.bodies)child[a].text[j][e.pos]=a;}
   for(int j=0;j<M;j++)for(int z=0;z<plen[j];z++)cr[j][z]=p.text[j][z];
   for(int w:p.words){
    if((parentTests++&127)==0&&elapsed()>=cap){capped=true;break;}
    selectWord(w);GrowthState state{};initialize(state.s);if(!closure(state))return 10;
    int forced=-1;bool conflict=false;
    for(int j:e.bodies)if(state.s.pos[j]>e.pos){int a=state.letters[j][e.pos];if(forced>=0&&forced!=a)conflict=true;forced=a;}
    if(conflict)continue;
    for(int a=0;a<A;a++){
     if(forced>=0&&forced!=a)continue;GrowthState t=state;bool good=true;childrenTested++;
     for(int j:e.bodies){if(t.s.pos[j]>e.pos){if(t.letters[j][e.pos]!=a)good=false;}else if(t.s.pos[j]==e.pos){int g=ct[j][e.pos];if(!place(t.s,g,t.s.deck[j][rd[a]]))good=false;else advance(t,j,a);}else return 11;}
     rootTests++;if(good&&closure(t))child[a].words.push_back(w);
    }
   }
   if(capped)break;
   for(auto&q:child)if(!q.words.empty())next.push_back(std::move(q));
  }
  if(capped)break;
  for(int j:e.bodies)plen[j]++;
  uint64_t before=next.size();sort(next.begin(),next.end(),lessPrefix);if(next.size()>size_t(width)){next.resize(width);trimmed=true;}
  front=std::move(next);steps=step+1;
  completeDepth=*min_element(plen,plen+M);describeStep(step,e,front,before,completeDepth);
  if(front.empty())break;
 }
 cout<<"{\"type\":\"summary\",\"status\":\""<<(capped?"CAPPED":front.empty()?"EMPTY":"FRONTIER")<<"\",\"keys\":0,\"steps\":"<<steps<<",\"complete_depth\":"<<completeDepth<<",\"retained\":"<<front.size()<<",\"trimmed\":"<<(trimmed?"true":"false")<<",\"root_tests\":"<<rootTests<<",\"parent_tests\":"<<parentTests<<",\"children_tested\":"<<childrenTested<<",\"seconds\":"<<elapsed()<<"}\n";
}
