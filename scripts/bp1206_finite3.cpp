// Complete reduced puzzle key sets: old engine, fast engine, literal enumerator.
#define CD1186_LIBRARY
#ifdef ORIGINAL1203
#include "bm1203_solver.cpp"
using Test=Memory;
#else
#include "bp1206_solver3.cpp"
using Test=Fast;
#endif
#include <set>
#include <map>
array<int,4> ls(int name,int h,int x){
 if(name==0)return {((2*x+1)*(1+(13*h+29)%166))%167,x,0,0};
 if(name==1){int v=1;for(int z=0;z<(x+(7*h+3)%88)%88;z++)v=v*3%89;return {v,x,0,0};}
 int a=1,b=1;string q;for(int n=x+1;n;n/=2)q=char('0'+n%2)+q;for(size_t i=1;i<q.size();i++)if(q[i]=='0')b+=a;else a+=b;
 return {(a+(1+(11*h+7)%96)*b)%97,b,a,x};
}
int lr(int name,int h,int x){int n=0;auto z=ls(name,h,x);for(int y=0;y<83;y++)n+=ls(name,h,y)<z;return n;}
int lc(int b,int x){if(!b)return x;int e=2*b+1;while(gcd(e,82)!=1)e++;int z=1,a=(x+3*b)%83;for(int j=0;j<e;j++)z=z*a%83;return (z+b*b)%83;}
int state(int name,int b,int t,int a,int prev,int u,int c,const vector<int>&tau){int base=t<49?t:t-(b?57:54);int h=mod(base+(t?tau[prev]:0),13);int x=lr(name,h,mod(u*(a+1)+c,83));return t<49?x:lc(b,x);}
string sig(int u,int c,const vector<int>&tau,const vector<int>&aa,const array<int,83>&q,const vector<vector<int>>&ct){
 ostringstream s;s<<u<<';'<<c<<'|';for(int a=0;a<2;a++)s<<tau[a]<<',';s<<'|';for(int a:aa)s<<a;s<<'|';array<bool,83>seen{};for(auto&r:ct)for(int g:r)seen[g]=true;for(int g=0;g<83;g++)if(seen[g])s<<g<<':'<<q[g]<<',';return s.str();
}
vector<string> split(const string&s,char c){vector<string>r;istringstream f(s);string v;while(getline(f,v,c))r.push_back(v);return r;}
set<string> expanded(const set<string>&raw,const map<pair<int,int>,pair<int,int>>&reps){
 set<string>out;
 for(auto&s:raw){auto z=split(s,'|'),head=split(z[0],';');int u=stoi(head[0]),c=stoi(head[1]);
  if(reps.at({u,c})!=make_pair(u,c))continue;
  auto tv=split(z[1],',');int tau[2]={stoi(tv[0]),stoi(tv[1])};
  for(auto [alias,rep]:reps)if(rep==make_pair(u,c)){
   int mapA[2],nt[2];for(int a=0;a<2;a++){int x=mod(alias.first*(a+1)+alias.second,83);mapA[a]=x==mod(u+c,83)?0:1;nt[a]=tau[mapA[a]];}
   ostringstream o;o<<alias.first<<';'<<alias.second<<'|'<<nt[0]<<','<<nt[1]<<",|";
   for(char a:z[2])o<<(mapA[0]==a-'0'?0:1);o<<'|'<<z[3];out.insert(o.str());
  }
 }
 return out;
}
int main(int argc,char**argv){
 if(argc!=3)return 2;int name=stoi(argv[1]);ofstream o(argv[2]);mt19937 rng(1206104200);o<<"{\"status\":\"PASS\",\"rows\":[";
 map<pair<int,int>,pair<int,int>>reps;map<Bits,pair<int,int>>first;
 for(int u:{1,82})for(int c:{0,3}){Bits m=(Bits(1)<<mod(u+c,83))|(Bits(1)<<mod(2*u+c,83));auto v=make_pair(u,c);first.emplace(m,v);reps[v]=first[m];}
 for(int z=0;z<12;z++){
  int n=z<6?2:51;vector<vector<int>>pt(2,vector<int>(n)),ct=pt;vector<int>tau(27);for(int&t:tau)t=rng()%3;array<int,83>sigma; iota(sigma.begin(),sigma.end(),0);shuffle(sigma.begin(),sigma.end(),rng);
  for(int b=0;b<2;b++)for(int t=0;t<n;t++){pt[b][t]=rng()%2;ct[b][t]=sigma[state(name,b,t,pt[b][t],t?pt[b][t-1]:0,1,0,tau)];}
  set<string>got,want;
  for(int u:{1,82})for(int c:{0,3}){
   Test en;en.A=2;en.name=name;en.init();en.r=3;en.periods={13};en.ks={0};en.us={u};en.es={1};en.cs={c};for(auto&v:en.offsets)v={0};en.enumerate=true;en.deadline=chrono::steady_clock::now()+chrono::seconds(25);if(z>=6)en.sigma=vector<int>(sigma.begin(),sigma.end());
   int best=0;Answer witness;array<int,27>wt;
#ifdef ORIGINAL1203
   auto result=en.run(ct,{},false,best,witness,wt);
#else
   auto result=en.runFast(ct,{});
#endif
   if(result.status==2)return 10;
   for(auto&s:en.solutionSet)got.insert(to_string(u)+';'+s);
   for(int a=0;a<3;a++)for(int b=0;b<3;b++){
    vector<int>tv(27);tv[0]=a;tv[1]=b;int num=z<6?16:1;
    for(int p=0;p<num;p++){
     vector<int>aa;array<int,83>q,owner;q.fill(-1);owner.fill(-1);bool ok=true;int pos=0;
     if(z>=6)for(int x=0;x<83;x++){q[sigma[x]]=x;owner[x]=sigma[x];}
     for(int body=0;body<2&&ok;body++)for(int t=0;t<n&&ok;t++,pos++){
      int cr=z<6?(p>>pos)&1:-1,prev=t?aa.back():0,g=ct[body][t];
      if(z>=6){for(int letter=0;letter<2;letter++)if(state(name,body,t,letter,prev,u,c,tv)==q[g])cr=letter;if(cr<0){ok=false;break;}}
      int x=state(name,body,t,cr,prev,u,c,tv);
      if((q[g]>=0&&q[g]!=x)||(owner[x]>=0&&owner[x]!=g)){ok=false;break;}q[g]=x;owner[x]=g;aa.push_back(cr);
     }
     if(ok)want.insert(sig(u,c,tv,aa,q,ct));
    }
   }
  }
#ifndef ORIGINAL1203
  // Exercise the actual joint skip branch, not just class expansion in isolation.
  Fast joint;joint.A=2;joint.r=3;joint.name=name;joint.init();joint.periods={13};joint.ks={0};joint.us={1,82};joint.es={1};joint.cs={0,3};for(auto& v:joint.offsets)v={0};joint.enumerate=true;joint.deadline=chrono::steady_clock::now()+chrono::seconds(25);if(z>=6)joint.sigma=vector<int>(sigma.begin(),sigma.end());
  auto jr=joint.runFast(ct,{});if(jr.status==2||(z<6&&joint.aliased!=1))return 14;
  set<string>jg;
  for(auto& str:joint.solutionSet){auto parts=split(str,'|');int c=stoi(parts[0]),a=parts[2][0]-'0',state=-1;for(auto& pair:split(parts[3],',')){auto v=split(pair,':');if(stoi(v[0])==ct[0][0])state=stoi(v[1]);}if(state<0)return 15;int x=0;while(joint.ranks[0][x]!=state)x++;int u=mod((x-c)*power(a+1,81,83),83);jg.insert(to_string(u)+';'+str);}
  if(expanded(jg,reps)!=want)return 16;
#endif
  auto exp=expanded(got,reps);if(got!=want||exp!=want){cerr<<"FAIL "<<z<<' '<<got.size()<<' '<<want.size()<<' '<<exp.size()<<endl;return 11;}
  if(z)o<<',';o<<"{\"case\":"<<z<<",\"cross49\":"<<(z>=6?"true":"false")<<",\"keys\":"<<got.size()<<",\"same_independent_keyset\":true,\"same_expanded_quotient_keyset\":true}";
 }
 o<<"]}\n";
}
