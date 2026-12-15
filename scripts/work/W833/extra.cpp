// Three older ranks. No pair crosses a reset. Full coefficient agreement
// after changing projective charts. Output counts only.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <vector>
using namespace std;
using Data=vector<vector<int>>;
using Mask=uint64_t;
constexpr int countRows=42*41*41*81;
using Hits=vector<unsigned char>;
inline bool passA(const unsigned *base,const unsigned *extra,int n){
    Mask found=0;
    for(int i=0;i<n;i+=16){
        for(int j=0;j<16;j++) found|=Mask(1)<<((base[i+j]+extra[i+j])%41);
        if(__builtin_popcountll(found)>37) return false;
    }
    return true;
}
Hits forward(const Data& zs){
    vector<array<unsigned,6>> e;
    for(auto &z:zs) for(int t=4;t+1<int(z.size());t+=2){
        array<unsigned,6> q;
        for(int i=0;i<6;i++) q[i]=z[t+i-4]%41;
        e.push_back(q);
    }
    assert(!e.empty());
    // Padding by an existing observation cannot affect support.
    while(e.size()%16) e.push_back(e.front());
    int n=e.size();
    vector<unsigned> current(n),two(n),base(n),old(81*n);
    for(int j=1;j<=80;j++){
        int offset=(j-1)/40;
        unsigned coeff=(j-1)%40+1;
        for(int i=0;i<n;i++) old[j*n+i]=coeff*e[i][offset];
    }
    Hits hits(countRows);
    int h=0;
    for(int l=0;l<=41;l++){
        for(int i=0;i<n;i++) current[i]=(l==41?e[i][5]:e[i][4]+l*e[i][5]);
        for(int u=0;u<41;u++){
            for(int i=0;i<n;i++) two[i]=current[i]+e[i][2]*u;
            for(int v=0;v<41;v++){
                for(int i=0;i<n;i++) base[i]=two[i]+e[i][3]*v;
                for(int d=0;d<=80;d++) hits[h++]=passA(base.data(),old.data()+d*n,n);
            }
        }
    }
    assert(h==countRows);
    return hits;
}

Hits reverse_route(const Data& zs){
    // Use end-to-start indices for the last complete pair and the two
    // earlier pairs. The chart (p,1) and (1,0) replaces (1,p) and (0,1).
    vector<unsigned char> x,y,u,v,s,t;
    for(auto it=zs.rbegin();it!=zs.rend();it++){
        auto &z=*it;
        for(int j=int(z.size())-1-z.size()%2;j>=5;j-=2){
            y.push_back(z[j]); x.push_back(z[j-1]);
            v.push_back(z[j-2]); u.push_back(z[j-3]);
            t.push_back(z[j-4]); s.push_back(z[j-5]);
        }
    }
    int n=x.size();
    Mask bits[82];
    for(int i=0;i<82;i++) bits[i]=Mask(1)<<(i%41);
    vector<unsigned char> now(n),base(n),old(n),mul(41*n);
    for(int j=0;j<41;j++) for(int i=0;i<n;i++) mul[j*n+i]=u[i]*j%41;
    Hits hits(countRows,2);
    for(int a=0;a<42;a++){
        int k=1;
        if(a>0 && a<41) while((a*k)%41!=1) ++k;
        int line=a==41?0:(a==0?41:k);
        for(int i=0;i<n;i++) now[i]=a==41?x[i]%41:(y[i]+x[i]*a)%41;
        for(int b=0;b<=80;b++){
            int coeff=b<=40?b:b-40;
            int id=(b>40?40:0)+coeff*k%41;
            for(int i=0;i<n;i++)
                old[i]=(now[i]+coeff*(b>40?t[i]:s[i]))%41;
            for(int c=0;c<41;c++){
                for(int i=0;i<n;i++) base[i]=(old[i]+v[i]*c)%41;
                for(int d=0;d<41;d++){
                    auto *part=mul.data()+d*n;
                    Mask seen=0;
                    int i=0;
                    for(;i+15<n;i+=16){
                        for(int j=0;j<16;j++) seen|=bits[base[i+j]+part[i+j]];
                        if(__builtin_popcountll(seen)>=38) break;
                    }
                    if(i+15>=n) for(;i<n;i++) seen|=bits[base[i]+part[i]];
                    int index=((line*41+d*k%41)*41+c*k%41)*81+id;
                    assert(hits[index]==2);
                    hits[index]=__builtin_popcountll(seen)<38;
                }
            }
        }
    }
    return hits;
}
int main(){
    int n;
    while(scanf("%d",&n)==1){
        Data zs(n);
        for(auto &z:zs){
            int k;
            if(scanf("%d",&k)!=1) return 1;
            z.resize(k);
            for(auto &x:z) if(scanf("%d",&x)!=1 || x<0 || x>=82) return 2;
        }
        clock_t start=clock();
        auto a=forward(zs);
        clock_t mid=clock();
        auto b=reverse_route(zs);
        clock_t end=clock();
        assert(a==b);
        int hist[3]={};
        for(int i=0;i<countRows;i++) if(a[i]) hist[(i%81+39)/40]++;
        printf("%.8f %.8f %d %d %d\n",double(mid-start)/CLOCKS_PER_SEC,double(end-mid)/CLOCKS_PER_SEC,
               hist[0],hist[1],hist[2]);
    }
}
