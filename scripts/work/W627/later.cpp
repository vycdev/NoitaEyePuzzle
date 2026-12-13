#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Row=array<int,9>;
using Matrix=vector<Row>;
using V=vector<int>;
using Byte=signed char;
constexpr int p=83,pp=p*p,N=pp*p;
int bad(int x){return !(x<32 || (x>=36 && x<=38) || (x>=41 && x<=43) || x==55 || x==56 || x==60);}
int sub(int x,int y){return x>=y?x-y:x+p-y;}
int forward(const Matrix& data,const V& w,int mask,int l){
    int a=__builtin_ctz(mask),b=__builtin_ctz(mask&(mask-1)),c=31-__builtin_clz(mask);
    vector<Byte> prev(N),next(N),charge(N);
    for(int i=0;i<N;i++)charge[i]=l*(bad(i%p)+bad(i/p%p)+bad(i/pp));
    for(int t=0;t<int(data.size());t++){
        auto &r=data[t];
        for(int x=0;x<p;x++)for(int y=0;y<p;y++){
            int i=x*pp+y*p,j=sub(r[a],x)*pp+sub(r[b],y)*p+r[c];
            // Two contiguous pieces separated by wraparound.
            for(int z=0;z<=r[c];z++)
                next[i+z]=max(int(prev[i+z]),int(prev[j-z])+w[t]-charge[i+z]);
            for(int z=r[c]+1;z<p;z++)
                next[i+z]=max(int(prev[i+z]),int(prev[j+p-z])+w[t]-charge[i+z]);
        }
        next.swap(prev);
    }
    return int(*max_element(prev.begin(),prev.end()));
}
// In reverse, from state x the next y is prescribed. Update both
// directions of each involution without any auxiliary table.
int backward(const Matrix& data,const V &w,int mask,int l){
    V ids;
    for(int j=0;j<9;j++)if(mask>>j&1)ids.push_back(j);
    V a(N),cost(N);
    for(int x=0;x<N;x++){
        int v=x;
        for(int j=0;j<3;j++,v/=83){
            int k=v%83;
            if(k>=30 && string("!\"'(),-.:;?").find(char(k+3))==string::npos)cost[x]+=l;
        }
    }
    for(int t=int(data.size())-1;t>=0;t--){
        for(int x=0;x<N;x++){
            int y=0,i=x;
            for(int j=0;j<3;j++,i/=83)y=y*83+(data[t][ids[j]]+83-i%83)%83;
            // reverse digit order again to match the low-digit-first ids
            y=y/pp+p*(y/p%p)+pp*(y%p);
            if(y<x)continue;
            int first=a[x],last=a[y];
            a[x]=max(first,last+w[t]-cost[y]);
            a[y]=max(last,first+w[t]-cost[x]);
        }
    }
    return *max_element(a.begin(),a.end());
}
int small(const Matrix& data,const V& w,int l){
    int best=0;
    for(int m=1;m<(1<<data.size());m++){
        int score=0;
        for(int i=0;i<int(w.size());i++)if(m>>i&1)score+=w[i];
        for(int j=0;j<3;j++){
            int low=999;
            for(int a=0;a<83;a++){
                int errors=0,x=a;
                for(int t=0;t<int(data.size());t++)if(m>>t&1){
                    x=sub(data[t][j],x);
                    errors+=bad(x);
                }
                low=min(low,errors);
            }
            score-=l*low;
        }
        best=max(best,score);
    }
    return best;
}
int main(int argc,char **argv){
    auto start=chrono::steady_clock::now();
    string tag,d,f;
    int r,h;
    while(cin>>tag>>r>>h>>d>>f){
        Matrix data(97);
        for(int j=0;j<r;j++){
            int n;cin>>n;
            for(int t=0,x;t<n;t++){cin>>x;if(t<97)data[t][j]=x;}
        }
        if(tag!="012345678")continue;
        V w(97);
        for(int &x:w){cin>>x;assert(cin);}
        for(int l:{1,2,3,4,5,6,9,12}){
            if(argc>1 && l%2!=stoi(argv[1]))continue;
            Matrix tiny(data.begin()+21,data.begin()+30);
            V label(w.begin()+21,w.begin()+30);
            int b=small(tiny,label,l);
            assert(b==forward(tiny,label,7,l) && b==backward(tiny,label,7,l));
            int score[512]={};
            for(int m=1;m<512;m++)if(__builtin_popcount(m)==3){
                score[m]=forward(data,w,m,l);
                cout<<l<<" "<<m<<" "<<score[m]<<"\n";
            }
            int low=999,cnt=0;
            V keep;
            for(int m=1;m<512;m++)if(__builtin_popcount(m)==3)
                for(int j=m+1;j<512;j++)if(!(m&j) && __builtin_popcount(j)==3){
                    int k=511-m-j;
                    if(k<=j)continue;
                    cnt++;
                    if(score[m]+score[j]+score[k]<low){
                        low=score[m]+score[j]+score[k];keep={m,j,k};
                    }
                }
            assert(cnt==280);
            for(int m:keep)assert(backward(data,w,m,l)==score[m]);
            cerr<<l<<" "<<low<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
            cout.flush();
        }
        break;
    }
}
