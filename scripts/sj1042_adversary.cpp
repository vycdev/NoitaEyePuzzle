// Synthetic puzzle text from the frozen P1/order-5 scoring table.
// Independent random position restrictions approximate letter-legality pruning.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
using namespace std;
struct State { double score=0; uint32_t ctx=0; string text; };
int main(int argc,char**argv){
 if(argc!=3)return 2;
 int A=stoi(argv[1]);vector<float> model;
 ifstream f(argv[2],ios::binary);float z;
 while(f.read(reinterpret_cast<char*>(&z),4))model.push_back(z);
 vector<size_t> pow(6,1),off(6,0);
 for(int n=1;n<=5;n++){pow[n]=pow[n-1]*A;if(n>1)off[n]=off[n-1]+pow[n-1];}
 if(model.size()!=off[5]+pow[5])return 3;
 string name,mode;int N,K,B;uint64_t seed;
 while(cin>>name>>mode>>N>>K>>B>>seed){
  mt19937_64 rng(seed);string out;double score=0;
  if(mode=="sample"){
   uint32_t ctx=0;
   for(int i=0;i<N;i++){
    int n=min(i+1,5);vector<double> prob(A);
    for(int a=0;a<A;a++)prob[a]=exp(model[off[n]+ctx*A+a]);
    discrete_distribution<int> d(prob.begin(),prob.end());int a=d(rng);
    score+=model[off[n]+ctx*A+a];out.push_back(char('A'+a));ctx=(ctx*A+a)%pow[4];
   }
  }else{
   vector<State> beam(1);
   for(int i=0;i<N;i++){
    vector<int> allowed(A);iota(allowed.begin(),allowed.end(),0);
    shuffle(allowed.begin(),allowed.end(),rng);allowed.resize(K);sort(allowed.begin(),allowed.end());
    vector<State> next;next.reserve(beam.size()*K);int n=min(i+1,5);
    for(auto const&s:beam)for(int a:allowed){
     State q;q.score=s.score+model[off[n]+s.ctx*A+a];q.ctx=(s.ctx*A+a)%pow[4];
     q.text=s.text;q.text.push_back(char('A'+a));next.push_back(move(q));
    }
    auto cmp=[](State const&a,State const&b){return a.score>b.score||(a.score==b.score&&a.text<b.text);};
    if((int)next.size()>B){nth_element(next.begin(),next.begin()+B,next.end(),cmp);next.resize(B);}
    sort(next.begin(),next.end(),cmp);beam=move(next);
   }
   out=beam[0].text;score=beam[0].score;
  }
  cout<<name<<" "<<score<<" "<<out<<"\n"<<flush;
 }
}
