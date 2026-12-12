// Contiguous one-way implications and their conjunction, without maps.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <iostream>
#include <vector>
using namespace std;
using V=vector<int>;
using T=array<int,3>;
struct Tape {
    V v,back,next;
    Tape(V input):v(input),back(v.size(),999999),next(back){
        V last(*max_element(v.begin(),v.end())+1,-1);
        for(int i=0;i<int(v.size());i++){
            int &j=last[v[i]];
            if(j>=0)next[j]=back[i]=i-j;
            j=i;
        }
    }
    int size()const{return v.size();}
};
V read(){int n;cin>>n; V x(n);for(int&v:x)cin>>v;assert(cin);return x;}
struct Stats {
    long long n=0;
    array<array<int,5>,3> best{};
    vector<array<int,4>> hits;
    Stats(int m):hits(m){}
};
void scan(const Tape& x,const Tape& y,int r,int p,Stats& stats,const vector<T>& windows,FILE* f){
    int nx=x.size(),ny=y.size();
    vector<array<unsigned char,2>> lens(nx*ny);
    for(int delta=1-ny;delta<nx;delta++){
        int a=max(0,delta),b=a-delta,n=min(nx-a,ny-b);
        int right=n,other=n;
        T mx{};
        for(int t=n-1;t>=0;t--){
            int i=a+t,j=b+t;
            int u=y.next[j],v=x.next[i];
            if(t+u<right && x.v[i]!=x.v[i+u])right=t+u;
            if(t+v<other && y.v[j]!=y.v[j+v])other=t+v;
            lens[i*ny+j]={(unsigned char)(right-t),(unsigned char)(other-t)};
            T lengths={min(right,other)-t,right-t,other-t};
            for(int k=0;k<3;k++){
                mx[k]=max(mx[k],lengths[k]);
                array<int,5> entry={-lengths[k],p,j,r,i};
                if(entry<stats.best[k])stats.best[k]=entry;
            }
        }
        // Independent scan of valid suffixes ending at each point.
        T replay{};
        int lo=0,lo2=0;
        for(int t=0;t<n;t++){
            int i=a+t,j=b+t, u=y.back[j],v=x.back[i];
            if(u<=t && x.v[i]!=x.v[i-u])lo=max(lo,t-u+1);
            if(v<=t && y.v[j]!=y.v[j-v])lo2=max(lo2,t-v+1);
            replay[1]=max(replay[1],t+1-lo);
            replay[2]=max(replay[2],t+1-lo2);
        }
        // Reset both pointers and check conjunction by previous-distance equality.
        lo=0;
        for(int t=0;t<n;t++){
            int u=y.back[b+t],v=x.back[a+t];
            if(u!=v)lo=max(lo,t-min(u,v)+1);
            replay[0]=max(replay[0],t-lo+1);
        }
        assert(replay==mx);
        stats.n+=n;
    }
    for(int w=0;w<int(windows.size());w++){
        auto [q,j,n]=windows[w];
        if(q!=p)continue;
        V rep;
        for(int t=0;t<n;t++)if(y.back[j+t]<=t)rep.push_back(t);
        for(int i=0;i+n<=nx;i++){
            // Earliest violation ordered by later, then earlier index.
            auto [u,v]=lens[i*ny+j];
            int h1=n,h2=n;
            for(int t:rep)if(x.v[i+t]!=x.v[i+t-y.back[j+t]]){h1=t;break;}
            for(int t=0;t<n;t++)if(x.back[i+t]<=t && y.v[j+t]!=y.v[j+t-x.back[i+t]]){h2=t;break;}
            assert(h1==min<int>(n,u)&&h2==min<int>(n,v));
            auto& d=stats.hits[w];d[0]++;d[1]+=min(h1,h2)==n;d[2]+=h1==n;d[3]+=h2==n;
            if(f){
                int s1=0,s2=0;
                if(h1<n)while(y.v[j+s1]!=y.v[j+h1]||x.v[i+s1]==x.v[i+h1])s1++;
                if(h2<n)while(x.v[i+s2]!=x.v[i+h2]||y.v[j+s2]==y.v[j+h2])s2++;
                unsigned char z[]={(unsigned char)h1,(unsigned char)s1,(unsigned char)h2,(unsigned char)s2};
                assert(fwrite(z,1,4,f)==4);
            }
        }
    }
}
int main(){
    for(int test=0;test<24;test++){
        int n=59+test;
        V x(n),y(n);
        for(int i=0;i<n;i++)x[i]=(i+test)%29,y[i]=(13*x[i]+7)%83;
        for(int bad=0;bad<=1;bad++){
            if(bad)y[test%2?n-1:0]=82; // choose a fresh rank below
            if(bad){
                for(int v=0;v<83;v++)if(find(y.begin(),y.end(),v)==y.end()){y[test%2?n-1:0]=v;break;}
            }
            Stats s(1);scan(x,y,0,0,s,{{0,0,n}},nullptr);
            assert(s.hits[0][1]==1-bad&&s.hits[0][2]==1&&s.hits[0][3]==1-bad);
        }
    }
    vector<Tape> eyes;
    for(int p=0;p<9;p++)eyes.emplace_back(read());
    int m;cin>>m;vector<T> windows(m);
    for(auto& w:windows)for(auto& i:w)cin>>i;
    FILE* f=fopen("generated/work_W547/free.bin","wb");assert(f);
    for(int setting=0;setting<16;setting++){
        Stats s(m);
        for(int r=1;r<=50;r++){
            Tape x(read());
            for(int p=0;p<9;p++)scan(x,eyes[p],r,p,s,windows,f);
        }
        cout<<s.n;
        for(auto entry:s.best){entry[0]*=-1;for(int a:entry)cout<<" "<<a;}
        for(auto row:s.hits)for(int a:row)cout<<" "<<a;
        cout<<endl;
    }
    assert(!fclose(f));
}
