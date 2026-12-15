// Joint substitution bound. The two panels need one column order.
#include "distance.cpp"
#include <vector>
#include <ctime>
struct alignas(32) Item {
    B extra[A][32];
    int mincost[A];
    int base;
    int index;
};
using Pool=vector<Item>;

// Supply a packed array of 64-character windows via source offsets.
static Pool make(int n,int width,const B *Q,const B *C,const int8_t *D,
                 const B *text,const int *starts,int length,const B *y,int ceiling){
    Word bad[A]={};
    B loss[64][A]={};
    for(int t=0;t<64;t++)for(int j=0;j<n;j++){
        bool ok=false;
        for(int r=0;r<n+(!t);r++) if(D[r*width+y[t]]==j)ok=true;
        if(!ok)bad[j]|=Word(1)<<t;
        loss[t][j]=1;
        for(int r=n-1+(!t);r>=0;r--) if(Q[r*width+C[j]]==y[t])loss[t][j]=0;
    }
    Pool result;
    result.reserve(length);
    for(int k=0;k<length;k++){
        const B *x=text+starts[k];
        Word pos[A]={};
        B audit[A][A]={};
        for(int t=63;t>=0;t--){
            pos[x[t]]|=Word(1)<<t;
            for(int j=0;j<n;j++)audit[x[t]][j]+=loss[t][j];
        }
        Item w{};
        w.index=k;
        w.base=0;
        for(int a=0;a<n;a++){
            int least=65;
            for(int j=0;j<n;j++){
                int cost=count(pos[a]&bad[j]);
                assert(cost==audit[a][j]);
                least=min(least,cost);
            }
            w.base+=least;
            w.mincost[a]=least;
            for(int j=0;j<32;j++)w.extra[a][j]=(j<n?audit[a][j]-least:90);
        }
        if(w.base<=ceiling)result.push_back(w);
    }
    sort(result.begin(),result.end(),[](const auto &a,const auto &b){
        return a.base==b.base?a.index<b.index:a.base<b.base;
    });
    return result;
}

static int penalty(const B *v,const B *w){
    B least=200;
    for(int k=0;k<32;k++)least=min(least,B(v[k]+w[k]));
    return least;
}

extern "C" int joint(int n,int width,const B *Q,const B *C,const int8_t *D,
                     const B *text,const int *starts,int length,const B *u,const B *v,
                     int ceiling,int64_t *totals,double seconds,int *pairs,int cap){
    int kept=0;
    double deadline=clock()+seconds*CLOCKS_PER_SEC;
    auto p=make(n,width,Q,C,D,text,starts,length,u,ceiling);
    auto q=make(n,width,Q,C,D,text,starts,length,v,ceiling);
    int order[A],freq[A]={};
    for(int k=0;k<length;k++)for(int t=0;t<64;t++)freq[text[starts[k]+t]]++;
    iota(order,order+n,0);
    sort(order,order+n,[&](int a,int b){return freq[a]>freq[b];});
    int best=ceiling+1,minlocal=ceiling+1;
    int64_t ties=0,base_pairs=0,joins=0,localties=0;
    for(const Item &x:p){
        if(clock()>deadline)return -1;
        if(q.empty() || x.base+q.front().base>ceiling)break;
        for(const Item &y:q){
            int cost=x.base+y.base;
            if(cost>ceiling)break;
            base_pairs++;
            for(int h=0;h<n && cost<=ceiling;h++){
                int j=order[h];
                cost+=penalty(x.extra[j],y.extra[j]);
            }
            if(cost>ceiling)continue;
            if(++joins>2000000)return -2;
            if(cost<minlocal){minlocal=cost;localties=0;}
            if(cost==minlocal)localties++;
            int matrix[A][A]={},dualcheck=0;
            for(int j=0;j<n;j++){
                int row=129;
                for(int h=0;h<n;h++){
                    matrix[j][h]=x.mincost[j]+y.mincost[j]+x.extra[j][h]+y.extra[j][h];
                    row=min(row,matrix[j][h]);
                }
                dualcheck+=row;
            }
            assert(dualcheck==cost);
            int k=minimum(n,n,matrix,order);
            assert(k>=cost);
            if(pairs && k<=ceiling){
                if(kept>=cap)return -3;
                pairs[2*kept]=x.index;pairs[2*kept+1]=y.index;kept++;
            }
            if(k<best){best=k;ties=0;}
            if(k==best && k<=ceiling)ties++;
        }
    }
    // Independent pass using the opposite panel as outer loop, the
    // reverse letter order and scalar minima. Confirm even a zero result.
    int64_t other=0, tested=0;
    for(const Item &y:q){
        if(clock()>deadline)return -1;
        if(p.empty() || y.base+p.front().base>ceiling)break;
        auto end=upper_bound(p.begin(),p.end(),ceiling-y.base,
                             [](int cost,const Item &w){return cost<w.base;});
        tested+=end-p.begin();
        for(auto it=p.begin();it!=end;it++){
            int remaining=ceiling-y.base-it->base;
            // Keep the five most frequent first in opposite order.
            for(int h=0;h<n && remaining>=0;h++){
                int j=order[h<min(n,5)?min(n,5)-1-h:n+4-h];
                int best=129;
                for(int k=n-1;k>=0;k--)best=min(best,int(y.extra[j][k]+it->extra[j][k]));
                remaining-=best;
            }
            if(remaining>=0)other++;
        }
    }
    assert(tested==base_pairs && other==joins);
    totals[0]=base_pairs; totals[1]=joins;totals[2]=minlocal;totals[3]=localties;
    totals[4]=best;totals[5]=ties;
    return kept;
}

// Hungarian residual bound. A used column has a cost greater than all
// real costs together. Every unbound letter has all unused columns.
extern "C" int remaining(int n,int m,const B *cost,const B *letters,U used){
    int matrix[A][A]={},ids[A];
    assert(m+__builtin_popcount(used)<=n);
    for(int k=0;k<m;k++){
        ids[k]=letters[k];
        for(int j=0;j<n;j++)
            matrix[ids[k]][j]=(used>>j&1)?200:cost[n*ids[k]+j];
    }
    int low=minimum(n,m,matrix,ids);
    assert(low<=128);
    return low;
}
