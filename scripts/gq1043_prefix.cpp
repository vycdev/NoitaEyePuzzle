// Independent recount: physical origin->site positions, no search/model includes.
#include <algorithm>
#include <array>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
int n,a,m,depth;vector<vector<int>> cipher,known;vector<int> readers;
using Action=array<array<unsigned char,83>,30>;
vector<Action> destinations;
Action build(int x,int k){
 vector<int> bank,rest,h(n,-1),inverse(n),t(n);for(int j=0;j<a;j++)bank.push_back(2*j);
 for(int j=0;j<n;j++)if(find(bank.begin(),bank.end(),j)==bank.end())rest.push_back(j);
 for(int j=0;j<a;j++)h[readers[j]]=bank[(j+k)%a];
 vector<int> unused;for(int j=0;j<n;j++)if(find(h.begin(),h.end(),j)==h.end())unused.push_back(j);
 int z=0;for(int j=0;j<n;j++)if(h[j]<0)h[j]=unused[z++];for(int j=0;j<n;j++)inverse[h[j]]=j;
 Action out{};for(int l=0;l<a;l++){
  iota(t.begin(),t.end(),0);int b=(l+k)%a;
  if(b){for(int j=0;j<a;j++)t[bank[j]]=bank[(j+b+x)%a];for(int j=0;j<(int)rest.size();j++)t[rest[j]]=rest[(j+3*b+x)%rest.size()];}
  for(int p=0;p<n;p++){int pull=inverse[t[(h[p]+1)%n]];out[l][pull]=p;}
 }return out;
}
bool legal(const vector<vector<int>>&crib,int word){
 int where[9][83],q[83],used[83],cursor[9]{};fill(q,q+n,-1);fill(used,used+n,-1);
 for(int j=0;j<m;j++)iota(where[j],where[j]+n,0);
 bool change=true;while(change){change=false;
  for(int j=m-1;j>=0;j--)while(cursor[j]<(int)cipher[j].size()){
   int p=cursor[j],g=cipher[j][p],l=-1;
   if(p<(int)crib[j].size()){
    l=crib[j][p];int origin=find(where[j],where[j]+n,readers[l])-where[j];
    if((q[g]>=0&&q[g]!=origin)||(used[origin]>=0&&used[origin]!=g))return false;
    q[g]=origin;used[origin]=g;
   }else if(q[g]>=0){auto it=find(readers.begin(),readers.end(),where[j][q[g]]);if(it==readers.end())return false;l=it-readers.begin();}
   else break;
   for(int origin=0;origin<n;origin++)where[j][origin]=destinations[word][l][where[j][origin]];
   cursor[j]++;change=true;
  }

 }
 // Complete the inferred naming to an explicit 83-symbol bijection.
 int next=0;for(int g=0;g<n;g++)if(q[g]<0){while(used[next]>=0)next++;q[g]=next;used[next]=g;}
 for(int g=0;g<n;g++)if(used[q[g]]!=g)return false;
 // Re-encrypt each supplied body prefix using independent physical positions.
 for(int j=0;j<m;j++){
  int physical[83];iota(physical,physical+n,0);
  for(int p=0;p<(int)crib[j].size();p++){
   int l=crib[j][p],origin=find(physical,physical+n,readers[l])-physical;
   if(origin==n||used[origin]!=cipher[j][p])return false;
   for(int o=0;o<n;o++)physical[o]=destinations[word][l][physical[o]];
  }
 }
 return true;
}

int main(){double cc;int width,kind;if(!(cin>>n>>a>>m>>cc>>width>>depth>>kind))return 2;
 cipher.resize(m);known.resize(m);for(int j=0;j<m;j++){int ll,cl;cin>>ll>>cl;cipher[j].resize(ll);known[j].resize(cl);for(int&v:cipher[j])cin>>v;for(int&v:known[j])cin>>v;}
 for(int l=0;l<a;l++)readers.push_back(n==83&&a==27?3*l:n*l/a);
 for(int x=0;x<a;x++)for(int k=0;k<a;k++)destinations.push_back(build(x,k));
 vector<pair<int,vector<int>>>ev;for(int p=0;p<depth;p++){vector<vector<int>>groups;for(int j=0;j<m;j++){int g=-1;for(int i=0;i<int(groups.size());i++)if(equal(cipher[j].begin(),cipher[j].begin()+p+1,cipher[groups[i][0]].begin())){g=i;break;}if(g<0)groups.push_back({j});else groups[g].push_back(j);}for(auto v:groups)ev.push_back({p,v});}
 int queries;cin>>queries;long failures=0,characters=0;for(int qi=0;qi<queries;qi++){string code;int word;cin>>code>>word;if(code=="-")code.clear();vector<vector<int>>crib(m);
 if(code.size()>ev.size()||word<0||word>=a*a)return 3;
 for(size_t z=0;z<code.size();z++)for(int j:ev[z].second){crib[j].push_back(code[z]-97);characters++;}
 if(!legal(crib,word)){failures++;cout<<"{\"type\":\"failure\",\"query\":"<<qi<<",\"word\":"<<word<<"}\n";}}
 cout<<"{\"queries\":"<<queries<<",\"characters\":"<<characters<<",\"failures\":"<<failures<<"}\n";return failures?1:0;}
