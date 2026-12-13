#include <algorithm>
#include <array>
#include <iostream>
#include <map>
#include <random>
#include <vector>
#include <stdexcept>
using namespace std;
using R=mt19937_64;
using Vec=vector<int>;
using Packet=array<Vec,9>;
Packet src,freeix,starts;
array<vector<Vec>,9> blocks,interior,groups;

#include "trails.h"
void setup(){
    for(int j=0;j<9;j++){
        int n,k;
        cin>>n;
        src[j].resize(n);
        for(int& x:src[j])cin>>x;
        cin>>k;
        map<int,int> h;
        for(int t=0;t<k;t++){
            int i;cin>>i;
            freeix[j].push_back(i);
            h[src[j][i]]++;
            if(t && freeix[j][t-1]+1==i)starts[j].push_back(i-1);
            else blocks[j].push_back({});
            blocks[j].back().push_back(i);
        }
        for(auto& b:blocks[j])trails[j].emplace_back(b,j);
        for(const auto& b:blocks[j])if(b.size()>2)interior[j].emplace_back(b.begin()+1,b.end()-1);
        map<int,Vec> classes;
        for(auto [x,c]:h)classes[c].push_back(x);
        for(auto& c:classes)groups[j].push_back(c.second);
    }
}
void permute(Vec& v,const Vec& ix,R& r){
    for(int k=ix.size();k>1;--k)
        swap(v[ix[k-1]],v[ix[uniform_int_distribution<int>(0,k-1)(r)]]);
}
void sample(Packet& p,int mode,R& r){
    p=src;
    for(int j=0;j<9;j++){
        auto& v=p[j];
        for(int t=0;;t++){
            if(t>=100000)throw runtime_error("proposal cap");
            if(mode==4||mode==5||mode==6+j){
                for(auto& trail:trails[j])trail.draw(v,r,mode!=4);
                if(adjacent_find(v.begin(),v.end())!=v.end())throw runtime_error("seam");
            }
            if(mode==0)permute(v,freeix[j],r);
            if(mode==1 || mode==2){
                for(auto& ix:(mode==1?blocks[j]:interior[j]))permute(v,ix,r);
            }
            if(mode==3){
                int tr[83]={};
                for(auto& ix:groups[j]){
                    Vec y=ix;
                    shuffle(y.begin(),y.end(),r);
                    for(size_t a=0;a<ix.size();a++)tr[ix[a]]=y[a];
                }
                for(int i:freeix[j])v[i]=tr[src[j][i]];
            }
            if(adjacent_find(v.begin(),v.end())==v.end())break;
        }
        auto inventory=[&](const Vec& ix){
            int d[83]={};
            for(int i:ix){d[v[i]]++;d[src[j][i]]--;}
            for(int x:d)if(x)throw runtime_error("inventory");
        };
        inventory(freeix[j]);
        if(mode==1||mode==2)for(auto& b:blocks[j]){
            inventory(b);
            if(mode==2)for(int i:{b.front(),b.back()})if(v[i]!=src[j][i])throw runtime_error("end");
        }
        if(mode==3){
            int tr[83]={},inv[83]={};
            for(int i:freeix[j]){
                int a=src[j][i],b=v[i];
                if((tr[a]&&tr[a]!=b+1)||(inv[b]&&inv[b]!=a+1))throw runtime_error("partition");
                tr[a]=b+1;inv[b]=a+1;
            }
        }
        for(int i=0;i<int(v.size());i++)if(v[i]!=src[j][i]&&!binary_search(freeix[j].begin(),freeix[j].end(),i))
            throw runtime_error("mask");
    }
}
bool single(int a){return !(a&(a-1));}
bool ok(int a,int b,int c){
    int u=a|b|c;
    return a&&b&&c&&!single(a|b)&&!single(a|c)&&!single(b|c)&&!single(u&(u-1));
}
struct Stats{
    int t=0,f=0,u=0,assign=0,sites=0,loss[9]={};
    int pooled=0,h=0,success=0,recip=0,types=0,span[3][3]={};
    void extra(){
        cout<<' '<<pooled<<' '<<h<<' '<<success<<' '<<recip<<' '<<types;
        for(auto& row:span)for(int x:row)cout<<' '<<x;
    }
    void send(){
        cout<<t<<' '<<f<<' '<<u<<' '<<4*t-u<<' '<<assign<<' '<<sites;
        for(int x:loss)cout<<' '<<t-x;
    }
};
Stats countTriangles(const Packet& p,bool extra){
    int m[83][83]={},deg[83]={},to[83][83];
    unsigned char mult[83][83][9]={};
    for(int j=0;j<9;j++)for(int i:starts[j]){
        int x=p[j][i],y=p[j][i+1];
        if(!(m[x][y]|m[y][x])){
            int a=min(x,y),b=max(x,y);
            to[a][deg[a]++]=b;
        }
        m[x][y]|=1<<j;
        ++mult[x][y][j];
    }
    Stats s;
    if(extra)for(int x=0;x<83;x++)for(int i=0;i<deg[x];i++){
        int y=to[x][i];
        s.recip+=m[x][y]&&m[y][x];
        s.types+=bool(m[x][y])+bool(m[y][x]);
    }
    auto visit=[&](int x,int y,int z){
        int a=m[x][y],b=m[y][z],c=m[z][x];
        if(extra&&a&&b&&c){
            ++s.pooled;
            int lo=(a&b&c)?0:(a&b||b&c||a&c)?1:2;
            int hi=ok(a,b,c)?2:single(a|b|c)?0:1;
            ++s.span[lo][hi];
        }
        if(!ok(a,b,c))return;
        ++s.t;s.f+=!(a&b || b&c || c&a);
        int common=511;
        for(int i=a;i;i&=i-1)for(int j=b&~(i&-i);j;j&=j-1)
            for(int k=c&~((i&-i)|(j&-j));k;k&=k-1){
                common&=(i&-i)|(j&-j)|(k&-k);
                ++s.assign;
                s.sites+=mult[x][y][__builtin_ctz(i)]*mult[y][z][__builtin_ctz(j)]*mult[z][x][__builtin_ctz(k)];
            }
        for(;common;common&=common-1)++s.loss[__builtin_ctz(common)];
    };
    for(int x=0;x<83;x++)for(int i=0;i<deg[x];i++){
        int y=to[x][i];
        for(int j=0;j<deg[y];j++){
            int z=to[y][j];
            if(!(m[x][z]|m[z][x]))continue;
            s.u+=ok(m[x][y]|m[y][x],m[y][z]|m[z][y],m[x][z]|m[z][x]);
            int old=s.sites;
            visit(x,y,z);visit(x,z,y);
            if(extra){
                auto ways=[&](int a,int b,int c){
                    int w=0;
                    for(int i=a;i;i&=i-1)for(int j=b&~(i&-i);j;j&=j-1)
                        for(int k=c&~((i&-i)|(j&-j));k;k&=k-1){
                            int d=__builtin_ctz(i),e=__builtin_ctz(j),f=__builtin_ctz(k);
                            w+=(mult[x][y][d]+mult[y][x][d])*(mult[y][z][e]+mult[z][y][e])*(mult[z][x][f]+mult[x][z][f]);
                        }
                    return w;
                };
                if(ways(m[x][y]|m[y][x],m[y][z]|m[z][y],m[x][z]|m[z][x])==1){
                    ++s.h;s.success+=s.sites-old;
                }
            }
        }
    }
    return s;
}
#ifndef SYNC_RUN
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    setup();
    int mode,show;
    while(cin>>mode>>show){
        array<uint32_t,8> seed;
        for(auto& x:seed)cin>>x;
        seed_seq seq(seed.begin(),seed.end());
        R r(seq);
        Packet p;
        bool filter=mode==16;
        if(filter)mode=15;
        sample(p,mode==15?0:mode,r);
        auto s=countTriangles(p,mode==15);
        if(filter){
            static int index=0;
            int id=index++;
            if(s.pooled!=44)continue;
            cout<<id<<' ';
        }
        s.send();
        if(mode==15)s.extra();
        if(show)for(auto& v:p)for(int x:v)cout<<' '<<x;
        cout<<'\n';
    }
}
#endif
