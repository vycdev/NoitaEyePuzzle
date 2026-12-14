#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using M=unsigned __int128;
using Profile=array<int,10>;
using Item=pair<M,int>;
const int group[5][2]={{3,1},{7,5},{8,0},{2,6},{4,-1}};
int n[9],c[9][135];
vector<Profile> layouts[9];
int pop(M m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
void build(int i){
    for(int bits=0;bits<1024;bits++)if(__builtin_popcount(bits)==n[i]%10){
        for(int w=0;w<10;w++)if(!(bits>>w&1)){
            Profile p={};
            for(int j=0;j<10;j++)p[j]=(j==w?-1:1)*(n[i]/10+((bits>>j)&1));
            layouts[i].push_back(p);
        }
    }
}
vector<Item> masks(int i,const string& seq,int a){
    vector<Item> v;
    M part[135][2]={};
    for(int t=0;t<n[i];t++){
        for(int d=0;d<=n[i]/10&&t+d<n[i];d++){
            if(seq[d]!='*'){
                int val=(c[i][t+d]+83*128-a*seq[d])%83;
                part[t][1]|=M(1)<<val;
            }
            if(d+1==n[i]/10)part[t][0]=part[t][1];
        }
    }
    for(auto& row:layouts[i]){
        int t=0;M m=0;
        for(int h:row){
            if(h>0)m|=part[t][h-n[i]/10];
            t+=abs(h);
        }
        assert(t==n[i]);
        v.emplace_back(m,pop(m));
    }
    return v;
}
// Independent generation places blocks from the opposite end,
// numbering labels by the complemented, reversed arithmetic.
void grow(const M parts[][2],int q,int l,int s,int w,int t,M m,vector<Item>& v){
    if(t==0){assert(!(l+s+w)); v.emplace_back(m,pop(m));return;}
    if(w)grow(parts,q,l,s,0,t-q,m,v);
    if(l)grow(parts,q,l-1,s,w,t-q-1,m|parts[t][1],v);
    if(s)grow(parts,q,l,s-1,w,t-q,m|parts[t][0],v);
}
vector<Item> check(int i,string seq,int a){
    vector<Item> v;
    M parts[136][2]={};
    int q=n[i]/10,r=n[i]-10*q;
    for(int end=q;end<=n[i];end++)
        for(int h=q;h<=min(q+1,end);h++)
            for(int d=h-1;d>=0;d--){
                if(seq[d]=='*')continue;
                int value=(a*int(seq[d])+83-c[i][end-h+d])%83;
                parts[end][h-q]|=M(1)<<value;
            }
    grow(parts,q,r,9-r,1,n[i],0,v);
    assert(v.size()==layouts[i].size());
    return v;
}
int main(int argc,char**){
    vector<string> keys;
    for(int f=0;f<4;f++){
        string word;cin>>word;
        for(int s:{1,-1}){
            for(int u=0;u<int(word.size());u++){
                string seq;
                for(int d=0;d<14;d++)seq+=word[(u+s*d+word.size())%word.size()];
                keys.push_back(seq);
            }
        }
    }
    for(int i=0;i<9;i++){
        cin>>n[i];for(int t=0;t<n[i];t++)cin>>c[i][t];
        build(i);
    }
    int total=0;
    for(string key:keys)for(int a=0;a<83;a++){
        if(argc>1&&(a!=37||key!=keys[230-15+11]))continue;
        for(auto g:group){
            auto u=masks(g[0],key,a);
            auto v=g[1]<0?vector<Item>{{0,0}}:masks(g[1],key,a);
            int best=84;
            for(auto x:u)if(x.second<best)
                for(auto y:v)if(y.second<best)best=min(best,pop(x.first|y.first));
            auto b=check(g[0],key,a);
            auto d=g[1]<0?vector<Item>{{0,0}}:check(g[1],key,a);
            int alt=84;
            for(auto x:d)if(x.second<alt)
                for(auto y:b)if(y.second<alt)alt=min(alt,y.second+pop(x.first&~y.first));
            assert(best==alt);
            cout<<best<<" ";
        }
        cout<<'\n';total++;
    }
    assert(total==(argc>1?1:230*83));
}
