// Search static layouts. Recompute the changing ranks' domains in each
// panel union and penalize the smallest number of unassigned ranks found.
#include <iostream>
#include <algorithm>
#include <vector>
#include <random>
#include <cmath>
#include <cstring>
using namespace std;
using mask=__uint128_t;
inline int first(mask m){return (uint64_t)m?__builtin_ctzll((uint64_t)m):64+__builtin_ctzll((uint64_t)(m>>64));}
inline int size(mask m){return __builtin_popcountll((uint64_t)m)+__builtin_popcountll(m>>64);}
inline mask bit(int i){return mask(1)<<i;}
const int N=83;
mask act[9],adj[9][N],must,allv=bit(83)-1;
int k,panels,visits,cut;
bool broad,insertGroup;
int colors[9][N],temp[N],best[N];
mt19937 gen;
struct Group{
    mask c,block[9];
    int n;
};
vector<Group> groups;
mask readmask(){
    mask m=0;int b;cin>>b;
    while(b--){int v;cin>>v;m|=bit(v);}
    return m;
}
int assign(int p,mask freev,unsigned* dom,int bad,int ub){
    if(!freev){
        if(bad<ub)memcpy(best,temp,sizeof best);
        return min(bad,ub);
    }
    if(++visits>cut || bad>=ub)return ub;
    int v=-1,small=100;
    for(mask z=freev;z;z&=z-1){
        int w=first(z),q=__builtin_popcount(dom[w]);
        if(q<small){small=q;v=w;if(!q)break;}
    }
    freev^=bit(v);
    for(unsigned a=dom[v];a;a&=a-1){
        int c=__builtin_ctz(a);
        unsigned tmp[N];memcpy(tmp,dom,sizeof tmp);
        for(mask z=adj[p][v]&freev;z;z&=z-1)tmp[first(z)]&=~(1u<<c);
        temp[v]=c;
        ub=assign(p,freev,tmp,bad,ub);
        if(ub==bad || visits>cut)return ub;
    }
    if(bad+1<ub)ub=assign(p,freev,dom,bad+1,ub);
    return ub;
}
struct Layout{
    int slot[30];
    mask freev;
    int evaluate(bool emit=false){
        int value=0;
        for(int p=0;p<panels;p++){
            mask free=freev&act[p];
            unsigned dom[N]={};
            for(int j=0;j<k;j++){
                Group& g=groups[slot[j]];
                for(mask z=free&~g.block[p];z;z&=z-1)dom[first(z)]|=1u<<j;
                if(emit)for(mask z=g.c;z;z&=z-1)temp[first(z)]=j;
            }
            visits=0;
            int missing=assign(p,free,dom,0,50);
            if(missing>0)value+=min(missing,10)*20+1;
            if(emit)memcpy(colors[p],best,sizeof best);
        }
        return value;
    }
    bool change(){
        int m=gen()%10;
        int n=m<5?1:m<9?2:3;
        if(broad)n=2+gen()%4;
        int idx[8],previous[8];
        mask pool=freev;
        int total=0;
        int required=0;
        int target=-1;
        if(insertGroup && gen()%3){
            target=gen()%groups.size();
            mask newset=groups[target].c;
            for(int i=0;i<k;i++)if(groups[slot[i]].c&newset){
                if(slot[i]==target)return false;
                previous[required]=slot[i];idx[required++]=i;
                total+=groups[slot[i]].n;pool|=groups[slot[i]].c;
            }
            n=min(8,required+1+int(gen()%2));
        }
        for(int i=required;i<n;i++){
            int a=gen()%k;
            if(pool&groups[slot[a]].c)return false;
            previous[i]=slot[a];idx[i]=a;pool|=groups[slot[a]].c;
            total+=groups[slot[a]].n;
        }
        if(target>=0){
            slot[idx[0]]=target;
            pool^=groups[target].c;
            total-=groups[target].n;
        }
        for(int j=target>=0?1:0;j<n;j++){
            mask req=pool&must;
            if(req)req&=-req;
            int choice=-1,cnt=0;
            int rem=n-j-1;
            for(int i=0;i<(int)groups.size();i++){
                auto& g=groups[i];
                if((g.c&req)!=req || (g.c&~pool))continue;
                if(g.n+rem>total || g.n+7*rem<total)continue;
                if(!rem && ((pool^g.c)&must))continue;
                if(gen()%++cnt==0)choice=i;
            }
            if(choice<0)return false;
            slot[idx[j]]=choice;pool^=groups[choice].c;
            total-=groups[choice].n;
        }
        if(broad){
            bool changed=false;
            for(int j=0;j<n;j++)
                if(find(previous,previous+n,slot[idx[j]])==previous+n)changed=true;
            if(!changed)return false;
        }
        if(total || (pool&must))return false;
        freev=pool;
        return true;
    }
};
int main(){
    int n,seed,steps;
    cin>>k>>panels>>n>>seed>>steps>>cut;gen.seed(seed);
    broad=steps>150000;insertGroup=steps>500000;
    must=readmask();
    for(int p=0;p<panels;p++){
        act[p]=readmask();
        for(mask z=act[p];z;z&=z-1)adj[p][first(z)]=readmask();
    }
    groups.resize(n);
    for(auto& g:groups){
        g.c=readmask();g.n=size(g.c);
        for(int p=0;p<panels;p++)for(mask z=g.c;z;z&=z-1)g.block[p]|=adj[p][first(z)];
    }
    Layout a;a.freev=allv;
    for(int i=0;i<k;i++){cin>>a.slot[i];a.freev^=groups[a.slot[i]].c;}
    int bv=a.evaluate(),score=bv;
    Layout elite=a;
    cerr<<bv<<" ";
    for(int t=0;t<steps && bv;t++){
        if(t%(broad?30000:5000)==(broad?29999:4999)){a=elite;score=bv;}
        Layout b=a;
        if(!b.change())continue;
        int v=b.evaluate();
        double heat=1.5+5.0*(1.-(t%5000)/5000.);
        if(broad)heat=2.+4.*(1.-(t%30000)/30000.);
        if(v<=score || gen()%1000000<1e6*exp((score-v)/heat)){a=b;score=v;}
        if(score<bv){
            elite=a;bv=score;
            cerr<<t<<":"<<bv<<" ";
        }
    }
    cerr<<endl;
    if(bv==0){
        elite.evaluate(true);
        for(int i=0;i<k;i++)cout<<elite.slot[i]<<" ";
        cout<<endl;
        for(int p=0;p<panels;p++){for(int z:colors[p])cout<<z<<" ";cout<<endl;}
    }
}
