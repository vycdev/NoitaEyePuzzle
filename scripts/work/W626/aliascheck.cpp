#include <algorithm>
#include <chrono>
#include <vector>
#include <cassert>
using namespace std;
using Clock=chrono::steady_clock;
static auto origin=Clock::now();
struct Section{
    int n=0;
    int a[11];
    int freq(int t)const{return count(a,a+n,t);}
};
struct Record{
    int start,end;
    Record *prev;
};
struct Check{
    int *y,m;
    vector<vector<Section>> rows;
    Record *head[1057]={};
    long long nodes=0;
    int depth=0;
    bool stopped=false;

    bool can(int t,int a,int b){
        if(!head[t])return true;
        for(int k=a;k<b;++k){
            Record *p=head[t];
            while(p && find(y+p->start,y+p->end,y[k])!=y+p->end)p=p->prev;
            if(!p)return true;
        }
        return false;
    }
    bool go(int i,int p,const Section *prior){
        depth=max(depth,min(p,m));
        if(p>=m)return true;
        if(i==(int)rows.size())return false;
        if(++nodes>200000000 || (!(nodes%1048576) && Clock::now()-origin>chrono::seconds(1200))){
            stopped=true;return true;
        }
        for(const Section &v:rows[i]){
            int b=p+v.n;
            if(b>m)return true;
            Record added[10];
            int touched[10],n=0;
            bool ok=true;
            for(int j=0;j<v.n;++j){
                int t=v.a[j];
                if(find(v.a,v.a+j,t)!=v.a+j)continue;
                if(prior->freq(t) && v.freq(t)==1)continue;
                if(!can(t,p,b)){ok=false;break;}
                touched[n]=t;
                added[n]={p,b,head[t]};
                head[t]=&added[n++];
            }
            if(ok && go(i+1,b,v.n?&v:prior))return true;
            for(int j=0;j<n;++j)head[touched[j]]=added[j].prev;
        }
        return false;
    }
    bool start(){
        for(int i=int(rows.size())-1;i>=0;--i)
            for(auto &v:rows[i])for(int j=0;j<v.n;j++)
                if(go(i+1,v.n-j,&v))return true;
        return false;
    }
};
extern "C" int audit(int nw,int *lengths,int *letters,int m,int *y,int sorted,int sep,long long *out){
    Check c;
    c.m=m;c.y=y;
    for(int i=0;i<nw;++i){
        if(sep && i)c.rows.push_back({Section{},Section{1,{1056}}});
        int n=lengths[i];
        Section p{};
        for(int k=0;k<n/2;++k){
            int a=letters[k],b=letters[n-k-1];
            if(sorted && a>b)swap(a,b);
            p.a[p.n++]=32*a+b;
        }
        c.rows.push_back({p});
        if(n%2){
            p.a[p.n++]=1024+letters[n/2];
            c.rows.back().push_back(p);
        }
        letters+=n;
    }
    bool yes=c.start();
    out[0]=c.nodes;out[1]=c.depth;
    return c.stopped?-1:yes;
}
