// Exact finite fibers and chronological search; no stochastic optimization.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <random>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
using namespace std;
double awake(){ULONGLONG x;QueryUnbiasedInterruptTime(&x);return x/1e7;}
struct Wake{Wake(){SetThreadExecutionState(ES_CONTINUOUS|ES_SYSTEM_REQUIRED);}~Wake(){SetThreadExecutionState(ES_CONTINUOUS);}};
template<class T>void arr(ostream&o,const T&v){o<<"[";bool first=true;for(auto x:v){if(!first)o<<",";first=false;o<<x;}o<<"]";}
struct Action{int u=-1,v=-1;bool active()const{return u>=0;}bool operator==(const Action&b)const{return u==b.u&&v==b.v;}bool operator<(const Action&b)const{return make_pair(u,v)<make_pair(b.u,b.v);}};
struct Key{array<Action,83>act;};
struct Data{
 int n,a,m,total=0;vector<int>len,ct,starts;array<int,83>phi,bank,mapping;Key planted;vector<int>sites;
 Data(string path){ifstream f(path);f>>n>>a>>m;if(n!=83||m!=9)throw runtime_error("geometry");len.resize(m);for(int &x:len){f>>x;starts.push_back(total);total+=x;}for(int&x:phi)f>>x;for(int&x:bank)f>>x;for(auto&x:planted.act)f>>x.u;for(auto&x:planted.act)f>>x.v;for(int&x:mapping)f>>x;ct.resize(total);for(int&x:ct)f>>x;if(!f)throw runtime_error("input");for(int r=0;r<83;r++)if(bank[r])sites.push_back(r);}
 bool legal(int r,Action x)const{if(x.u<0)return x.v==-1;if(x.u>=x.v||x.v>=83)return false;int q=(r+1)%83;if(q==x.u)q=x.v;else if(q==x.v)q=x.u;return !bank[q];}
 vector<Action>domain(int r)const{vector<Action>v(1);for(int u=0;u<83;u++)for(int w=u+1;w<83;w++)if(legal(r,{u,w}))v.push_back({u,w});return v;}
 bool eval(const Key&k,vector<int>&tok,bool opening=true)const{
  tok.clear();tok.reserve(total);
  array<int,83>p;int off=0;
  for(int b=0;b<m;b++){
   p=phi;int t=0;
   for(;t<len[b];t++){
    int r=p[ct[off+t]];if(!bank[r])return false;tok.push_back(r);auto x=k.act[r];
    if(x.u<0){for(int&i:p){if(++i==83)i=0;}}
    else for(int&i:p){if(++i==83)i=0;if(i==x.u)i=x.v;else if(i==x.v)i=x.u;}
   }off+=t;
  }
  // Same ciphertext with injective deterministic reads already implies same LCP,
  // but assert the exact geometry explicitly in every retained model.
  if(opening){static const int cp[36]={24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20};int z=0;for(int b=0;b<m;b++)for(int c=b+1;c<m;c++){int t=0;while(t<min(len[b],len[c])&&tok[starts[b]+t]==tok[starts[c]+t])t++;if(t!=cp[z++])throw runtime_error("LCP failure");}}
  return true;
 }
 int active(const Key&k)const{int n=0;for(int r:sites)n+=k.act[r].active();return n;}
};
struct Record{Key witness,maskw,countw;uint64_t keys=0,mask=0,count=0;int minchanges=84;};
struct Audit{
 Data d;double begin,seconds;map<vector<int>,Record>texts;vector<int>true_tokens;uint64_t evaluations=0,valid=0;vector<vector<Action>>fiber;vector<uint64_t>tried,accepted;uint64_t pair_tried=0,pair_valid=0;bool pair_complete=true;
 Audit(string p,double s):d(p),begin(awake()),seconds(s),fiber(83),tried(83),accepted(83){if(!d.eval(d.planted,true_tokens))throw runtime_error("planted invalid");}
 int changes(const Key&k)const{int n=0;for(int r:d.sites)n+=!(k.act[r]==d.planted.act[r]);return n;}
 bool samemask(const Key&k)const{for(int r:d.sites)if(k.act[r].active()!=d.planted.act[r].active())return false;return true;}
 void retain(const Key&k,const vector<int>&tok){auto&v=texts[tok];if(!v.keys)v.witness=k;v.keys++;v.minchanges=min(v.minchanges,changes(k));if(samemask(k)){v.mask++;v.maskw=k;}if(d.active(k)==d.active(d.planted)){v.count++;v.countw=k;}}
 void single(){vector<int>tok;Key k=d.planted;retain(k,true_tokens);for(int r:d.sites){for(auto x:d.domain(r)){tried[r]++;evaluations++;k.act[r]=x;if(d.eval(k,tok)){accepted[r]++;fiber[r].push_back(x);if(!(x==d.planted.act[r])){valid++;retain(k,tok);}}}k.act[r]=d.planted.act[r];}}
 void pair(){
  // Exact radius-two slice whose changed actions individually survive radius one.
  // Retain every action, including same-output actions: merging them is unsound
  // for interactions. All combinations are replayed; cap is reported honestly.
  Key k=d.planted;vector<int>tok;uint64_t tick=0;
  for(size_t i=0;i<d.sites.size();i++)for(size_t j=i+1;j<d.sites.size();j++){
   int r=d.sites[i],s=d.sites[j];
   for(auto x:fiber[r]){if(x==d.planted.act[r])continue;k.act[r]=x;for(auto y:fiber[s]){
    if(y==d.planted.act[s])continue;
    if((++tick&1023)==0&&(awake()-begin>=seconds||texts.size()>=20000)){pair_complete=false;return;}
    k.act[s]=y;pair_tried++;evaluations++;if(d.eval(k,tok)){pair_valid++;retain(k,tok);}
   }k.act[s]=d.planted.act[s];}k.act[r]=d.planted.act[r];
  }
 }
 void keyout(ostream&o,const Key&k){vector<int>x,y;for(auto a:k.act){x.push_back(a.u);y.push_back(a.v);}o<<"{\"x\":";arr(o,x);o<<",\"y\":";arr(o,y);o<<"}";}
 void output(string path){ofstream o(path);o<<setprecision(15)<<"{\"evaluations\":"<<evaluations<<",\"single_valid_alternatives\":"<<valid<<",\"pair_tried\":"<<pair_tried<<",\"pair_valid\":"<<pair_valid<<",\"pair_complete\":"<<(pair_complete?"true":"false")<<",\"global_complete\":false,\"awake_seconds\":"<<awake()-begin<<",\"single_domains\":[";bool first=true;for(int r:d.sites){if(!first)o<<",";first=false;o<<"{\"site\":"<<r<<",\"tried\":"<<tried[r]<<",\"accepted\":"<<accepted[r]<<"}";}o<<"],\"sequences\":[";first=true;for(auto&item:texts){if(!first)o<<",";first=false;auto&tok=item.first;auto&rec=item.second;o<<"{\"tokens\":";arr(o,tok);o<<",\"keys\":"<<rec.keys<<",\"same_mask_keys\":"<<rec.mask<<",\"same_count_keys\":"<<rec.count<<",\"minimum_changed_actions\":"<<rec.minchanges<<",\"witness\":";keyout(o,rec.witness);if(rec.mask){o<<",\"same_mask_witness\":";keyout(o,rec.maskw);}if(rec.count){o<<",\"same_count_witness\":";keyout(o,rec.countw);}o<<"}";}o<<"]}\n";}
};
struct Global{
 Data d;double begin,seconds;uint64_t nodes=0,leaves=0;bool complete=true;set<vector<int>>tokens;Key k;array<bool,83>known{};vector<vector<Action>>domains;
 Global(string p,double s):d(p),begin(awake()),seconds(s),k(d.planted),domains(83){for(int r:d.sites)domains[r]=d.domain(r);}
 void dfs(){
  if(!complete)return;if((++nodes&1023)==0&&awake()-begin>=seconds){complete=false;return;}
  // Replay each reset only until its first unknown action. Any uncovered read
  // before that is a sound pruning witness. Choose the earliest unknown event.
  array<int,83>p;int off=0,choose=-1,firsttime=10000;vector<int>out;
  for(int b=0;b<d.m;b++){p=d.phi;for(int t=0;t<d.len[b];t++){int r=p[d.ct[off+t]];if(!d.bank[r])return;out.push_back(r);if(!known[r]){if(t<firsttime){choose=r;firsttime=t;}break;}auto x=k.act[r];for(int&i:p){if(++i==83)i=0;if(i==x.u)i=x.v;else if(i==x.v)i=x.u;}}off+=d.len[b];}
  if(choose<0){leaves++;tokens.insert(out);return;}
  known[choose]=true;for(auto x:domains[choose]){k.act[choose]=x;dfs();if(!complete)break;}known[choose]=false;
 }
 void output(string p){ofstream o(p);o<<"{\"nodes\":"<<nodes<<",\"leaves\":"<<leaves<<",\"complete\":"<<(complete?"true":"false")<<",\"distinct_sequences\":"<<tokens.size()<<",\"awake_seconds\":"<<awake()-begin<<"}\n";}
};
void physical_audit(string packet,string witnesses,string output){
 Data d(packet);array<int,83>inv,S;for(int c=0;c<83;c++)inv[d.phi[c]]=c;for(int c=0;c<83;c++)S[c]=inv[(d.phi[c]+82)%83];
 ifstream f(witnesses);uint64_t count;f>>count;vector<int>tok(d.total);uint64_t characters=0;double begin=awake();
 for(uint64_t z=0;z<count;z++){
  Key k;for(int&x:tok)f>>x;for(auto&x:k.act)f>>x.u;for(auto&x:k.act)f>>x.v;if(!f)throw runtime_error("witness truncation");
  for(int r:d.sites)if(!d.legal(r,k.act[r]))throw runtime_error("illegal witness");
  int off=0;for(int b=0;b<d.m;b++){
   array<int,83>deck,old;for(int i=0;i<83;i++)deck[i]=i;
   for(int t=0;t<d.len[b];t++){
    int r=tok[off+t];if(r<0||r>=83||!d.bank[r]||deck[inv[r]]!=d.ct[off+t])throw runtime_error("physical mismatch");
    auto action=k.act[r];int u=action.u<0?-1:inv[action.u],v=action.v<0?-1:inv[action.v];old=deck;
    for(int q=0;q<83;q++)deck[q]=old[S[q==u?v:q==v?u:q]];
    characters++;
   }off+=d.len[b];
  }
 }
 ofstream o(output);o<<"{\"status\":\"PASS\",\"witnesses\":"<<count<<",\"characters\":"<<characters<<",\"awake_seconds\":"<<awake()-begin<<",\"representation\":\"Independent ordinary physical slot-to-card deck; Dnew(q)=Dold(S(T_letter(q))).\"}\n";
}
void oracle(string packet,int trials,string output){
 Data d(packet);array<int,83>inv,S;for(int c=0;c<83;c++)inv[d.phi[c]]=c;for(int c=0;c<83;c++)S[c]=inv[(d.phi[c]+82)%83];
 vector<vector<Action>>domains(83);for(int r:d.sites)domains[r]=d.domain(r);mt19937_64 rng(202610272023ULL);uint64_t full=0,miss=0;
 for(int j=0;j<trials;j++){
  Key k=d.planted;int changes=j%4==3?d.a:j%4;for(int z=0;z<changes;z++){int r=d.sites[rng()%d.a];k.act[r]=domains[r][rng()%domains[r].size()];}
  vector<int>production,independent;bool covered=d.eval(k,production);int off=0;bool valid=true;
  for(int b=0;b<d.m&&valid;b++){
   array<int,83>deck,old;for(int i=0;i<83;i++)deck[i]=i;
   for(int t=0;t<d.len[b];t++){
    int p=find(deck.begin(),deck.end(),d.ct[off+t])-deck.begin(),r=d.phi[p];if(!d.bank[r]){valid=false;break;}independent.push_back(r);
    auto action=k.act[r];int u=action.u<0?-1:inv[action.u],v=action.v<0?-1:inv[action.v];old=deck;
    for(int q=0;q<83;q++)deck[q]=old[S[q==u?v:q==v?u:q]];
   }off+=d.len[b];
  }
  if(valid!=covered||production!=independent)throw runtime_error("oracle disagreement");if(valid)full++;else miss++;
 }
 ofstream o(output);o<<"{\"status\":\"PASS\",\"trials\":"<<trials<<",\"full\":"<<full<<",\"incomplete\":"<<miss<<"}\n";
}
int main(int argc,char**argv){try{if(argc!=5)throw runtime_error("mode input seconds output");Wake wake;string mode=argv[1];if(mode=="audit"){physical_audit(argv[2],argv[3],argv[4]);}else if(mode=="oracle"){oracle(argv[2],stoi(argv[3]),argv[4]);}else if(mode=="global"){Global g(argv[2],stod(argv[3]));g.dfs();g.output(argv[4]);}else{Audit a(argv[2],stod(argv[3]));a.single();if(mode=="pairs")a.pair();a.output(argv[4]);}return 0;}catch(exception&e){cerr<<e.what()<<"\n";return 2;}}
