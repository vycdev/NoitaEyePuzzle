#include "index.hpp"
#include "masks.hpp"
using Freq=array<B,126>;
struct Counts{
    int maximum=-1;
    array<Spots,136> at;
};
using Table=array<Counts,9>;
template<typename F>
inline void bits(Mask x,F visit){
    for(int k:{0,64}){
        uint64_t v=x>>k;
        while(v){visit(k+__builtin_ctzll(v));v&=v-1;}
    }
}
// In the forward pass mark all but the first visit per state/sign.
// In reverse mark all but the last per state/letter.
template<bool reverse>
Freq count_forced(const B* x,const int* p,int n,Mask ok){
    int last[83]={},prev[136];
    Freq result={};
    for(int j=0;j<n;++j){
        int u=reverse?n-1-j:j;
        int& h=last[x[u]];
        Mask repeat=0;
        for(int i=h;i;i=prev[i-1])repeat|=forbidden[abs(p[i-1]-p[u])];
        prev[u]=h;
        h=u+1;
        bits(repeat&ok,[&](int a){++result[a];});
    }
    return result;
}
int main(){
    elapsed();
    for(int i=0;i<136;++i)for(int m=10;m<=135;++m)
        if(i%m==0)forbidden[i]|=Mask(1)<<(m-10);
    int threshold=-1;
    ofstream s(out+"predict.csv");
    s<<"lang,t,m,score,disjoint";
    for(int b=0;b<9;++b)s<<",total"<<b<<",max"<<b<<",runo"<<b<<",start"<<b;
    s<<"\n";
    for(auto& k:d.books)for(char t:string("VCA")){
        vector<Table> stats(126);
        for(int b=0;b<9;++b){
            auto y=d.wire[0][b].data();
            int n=d.len[b];
            for(int r=0;r<50;++r){
                auto& z=k.runs[r];
                vector<int> p(z.size()+1);
                for(int j=0;j<int(z.size());++j)p[j+1]=p[j]+k.step(z[j],t);
                for(int a=0;a+n<=int(z.size());++a){
                    auto x=z.data()+a;
                    auto q=p.data()+a;
                    Mask ok=allowed(x,y,q,n);
                    if(!ok)continue;
                    Freq f=count_forced<false>(y,q,n,ok);
                    assert(f==count_forced<true>(x,q,n,ok));
                    bits(ok,[&](int h){
                        auto& row=stats[h][b];
                        row.maximum=max(row.maximum,int(f[h]));
                        row.at[f[h]].add(r+1,a);
                    });
                }
            }
            cout<<k.lang<<" "<<t<<" "<<b<<" "<<elapsed()<<endl;
        }
        for(int h=0;h<126;++h){
            auto& tab=stats[h];
            int value=136;
            for(auto& row:tab)value=min(value,row.maximum);
            if(t=='V')threshold=max(threshold,value);
            Census c;
            Pair choice[9];
            int order[9];
            iota(order,order+9,0);
            for(int b=0;b<9;++b)for(int j=tab[b].maximum;j>=max(value,0);--j){
                auto& a=tab[b].at[j].points;
                c[b].points.insert(c[b].points.end(),a.begin(),a.end());
            }
            stable_sort(order,order+9,[&](int a,int b){return c[a].points.size()<c[b].points.size();});
            bool success=value>=0&&disjoint(c,order,choice);
            s<<k.lang<<","<<t<<","<<h+10<<","<<value<<","<<success;
            for(int b=0;b<9;++b){
                int total=0;
                for(auto& row:tab[b].at)total+=row.count;
                s<<","<<total<<","<<tab[b].maximum;
                if(success)s<<","<<choice[b].first<<","<<choice[b].second;
                else s<<",,";
            }
            s<<endl;
        }
    }
    assert(threshold>=0);
    for(int b=0;b<9;++b)index_by_panel[b].build(b);
    Set pending;
    for(int a=0;a<1000;++a)pending.insert(a);
    for(int m=10;m<=135;++m){
        for(auto& k:d.books){
            Set live=pending;
            for(int b:{4,5,7,6,2,8,1,3,0}){
                if(!live.any())break;
                auto a=hits(k,m,b,live,false,'V',0,nullptr,threshold);
                assert(a==hits(k,m,b,live,true,'V',0,nullptr,threshold));
                live=a;
            }
            pending.subtract(live);
        }
        cout<<"m "<<m<<" threshold "<<threshold<<" "<<windows<<" "<<candidates<<" "<<elapsed()<<endl;
    }
    assert(!pending.has(0));
    ofstream f(out+"predict-tail.csv");
    f<<"packet,at_or_above\n";
    for(int a=0;a<1000;++a)f<<a<<","<<!pending.has(a)<<"\n";
}
