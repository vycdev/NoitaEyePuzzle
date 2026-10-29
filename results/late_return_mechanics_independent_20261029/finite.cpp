#include <algorithm>
#include <array>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using P=vector<int>;
P mul(const P&a,const P&b){P c(a.size());for(int i=0;i<(int)a.size();i++)c[i]=a[b[i]];return c;}
P inv(const P&a){P b(a.size());for(int i=0;i<(int)a.size();i++)b[a[i]]=i;return b;}
vector<int> cyc(P a){vector<int> c,seen(a.size());for(int i=0;i<(int)a.size();i++)if(!seen[i]){int j=i,k=0;do{seen[j]=1;j=a[j];k++;}while(j!=i);c.push_back(k);}sort(c.begin(),c.end());return c;}
int main(int argc,char**argv){int n=atoi(argv[1]);P p(n);for(int i=0;i<n;i++)p[i]=i;vector<P> ps;do{ps.push_back(p);}while(next_permutation(p.begin(),p.end()));int z=ps.size();vector<P> is;for(auto&a:ps)is.push_back(inv(a)); long long eq=0,upd=0,conj=0,legal=0,up=0,conc=0,transfer=0,err=0;P u0,u1;bool witness=false;
// Physical equality for all decks and ordered sites.
for(auto&a:ps)for(auto&b:ps){P d=mul(inv(a),b);for(int x=0;x<n;x++)for(int y=0;y<n;y++){eq++;err+=(a[x]==b[y])!=(d[y]==x);}}
// Normalized triples; construct independent deck update by indexing.
for(auto&d:ps)for(int ai=0;ai<z;ai++)for(auto&b:ps){auto&a=ps[ai];P predicted=mul(is[ai],mul(d,b));for(int x=0;x<n;x++){int target=d[b[x]], location=0;while(a[location]!=target)location++;if(predicted[x]!=location)err++;}upd++;}
for(auto&d:ps)for(int ai=0;ai<z;ai++){P t=mul(is[ai],mul(d,ps[ai]));err+=cyc(t)!=cyc(d);conj++;}
for(auto&a:ps)if(a[0]!=0&&a[1]!=0)for(auto&b:ps)if(b[0]!=1&&b[1]!=1){legal++;P d=mul(inv(a),b);int prev=-1;bool rising=false;for(int t=0;t<2*n;t++){int hit=d[0]==0;if(prev==0&&hit==1)rising=true;prev=hit;d=mul(inv(a),mul(d,a));}if(rising){up++;if(!witness){u0=a;u1=b;witness=true;}}}
// Materialized sites versus independent label-location histograms for all word triples.
vector<vector<int>> sites(16),labels(16);for(int w=0;w<16;w++){P deck(n);for(int i=0;i<n;i++)deck[i]=i;P loc=deck;for(int t=0;t<4;t++){int a=(w>>(3-t))&1;auto&u=a?u1:u0;sites[w].push_back(deck[a]);for(int label=0;label<n;label++)if(loc[label]==a)labels[w].push_back(label);P next(n);for(int x=0;x<n;x++)next[x]=deck[u[x]];deck=next;P nextloc(n);for(int label=0;label<n;label++)for(int newsite=0;newsite<n;newsite++)if(u[newsite]==loc[label])nextloc[label]=newsite;loc=nextloc;}}
for(int a=0;a<16;a++)for(int b=0;b<16;b++)for(int c=0;c<16;c++){int ws[]={a,b,c};long long collision=0,cross=0,hist=0,hcross=0;vector<vector<int>> h(3,vector<int>(n));for(int i=0;i<3;i++)for(int x:labels[ws[i]])h[i][x]++;for(int i=0;i<3;i++)for(int j=0;j<3;j++)for(int x:sites[ws[i]])for(int y:sites[ws[j]]){collision+=x==y;if(i<j)cross+=x==y;}for(int x=0;x<n;x++){int q=h[0][x]+h[1][x]+h[2][x];hist+=q*q;hcross+=h[0][x]*h[1][x]+h[0][x]*h[2][x]+h[1][x]*h[2][x];}err+=(collision!=hist||cross!=hcross);conc++;}
// Matrix powers represented as integer masses / 2^depth; compare exhaustive words.
for(auto&d:ps)for(int site=0;site<n;site++)for(int dep=0;dep<=6;dep++){vector<long long> mass(n);mass[site]=1;for(int t=0;t<dep;t++){vector<long long> next(n);for(int x=0;x<n;x++){next[u0[x]]+=mass[x];next[u1[x]]+=mass[x];}mass=next;}long long mat=0,words=0;for(int x=0;x<n;x++)if(d[x]==x)mat+=mass[x];for(int w=0;w<(1<<dep);w++){int x=site;for(int t=0;t<dep;t++)x=((w>>t)&1?u1:u0)[x];words+=d[x]==x;}err+=mat!=words;transfer++;}
cout<<"{\"n\":"<<n<<",\"physical\":"<<eq<<",\"triples\":"<<upd<<",\"conjugations\":"<<conj<<",\"legal_keys\":"<<legal<<",\"upward\":"<<up<<",\"word_triples\":"<<conc<<",\"transfer\":"<<transfer<<",\"errors\":"<<err<<",\"witness0\":[";for(int i=0;i<n;i++)cout<<(i?",":"")<<u0[i];cout<<"],\"witness1\":[";for(int i=0;i<n;i++)cout<<(i?",":"")<<u1[i];cout<<"]}\n";return err?1:0;}
