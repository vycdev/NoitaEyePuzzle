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
 }return true;
}
int main(){
 double cap;int width,kind;if(!(cin>>n>>a>>m>>cap>>width>>depth>>kind))return 2;
 cipher.resize(m);known.resize(m);for(int j=0;j<m;j++){int ll,cl;cin>>ll>>cl;cipher[j].resize(ll);known[j].resize(cl);for(int&v:cipher[j])cin>>v;for(int&v:known[j])cin>>v;}
 for(int l=0;l<a;l++)readers.push_back(n==83&&a==27?3*l:n*l/a);
 for(int x=0;x<a;x++)for(int k=0;k<a;k++)destinations.push_back(build(x,k));
 if(kind!=2&&kind!=1)return 3;
 vector<int> lengths;if(kind==1)lengths={-1};else for(int l=0;l<=depth;l++)lengths.push_back(l);
 for(int length:lengths){auto crib=known;if(length>=0)for(auto&v:crib)v.resize(length);cout<<"{\"type\":\"true_curve\",\"length\":"<<length<<",\"legal_words\":[";bool comma=false;for(int w=0;w<a*a;w++)if(legal(crib,w)){cout<<(comma?",":"")<<w;comma=true;}cout<<"]}\n";}
 if(kind==1)return 0;
 for(int length:{8,12,16,20,24})if(length<=depth){
  vector<vector<int>> groups;
  for(int j=0;j<m;j++){
   int g=-1;for(int i=0;i<(int)groups.size();i++)if(equal(cipher[j].begin(),cipher[j].begin()+length,cipher[groups[i][0]].begin())){g=i;break;}
   if(g<0)groups.push_back({j});else groups[g].push_back(j);
  }
  for(auto group:groups){auto base=known;for(auto&v:base)v.resize(length-1);vector<int> parents;for(int w=0;w<a*a;w++)if(legal(base,w))parents.push_back(w);vector<int> counts(a);
   for(int l=0;l<a;l++){auto crib=base;for(int j:group)crib[j].push_back(l);for(int w:parents)if(legal(crib,w))counts[l]++;}
   cout<<"{\"type\":\"extension\",\"length\":"<<length<<",\"bodies\":[";for(int i=0;i<(int)group.size();i++)cout<<(i?",":"")<<group[i];cout<<"],\"parent_words\":"<<parents.size()<<",\"true_letter\":"<<known[group[0]][length-1]<<",\"legal_words_per_letter\":[";for(int l=0;l<a;l++)cout<<(l?",":"")<<counts[l];cout<<"]}\n";
  }
 }
}
