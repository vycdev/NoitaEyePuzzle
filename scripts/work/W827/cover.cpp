// Follow-up 2. A positive prefix path certifies other openings too.
// Keep anonymous move choices internal. Return just a bit for each plan.
#include "front.cpp"
namespace {
#ifdef DUAL
#include "dual.hpp"
#endif
struct State{U bank=0,land=0;};
void project(const Frontier&v,int frame,const B*full,int rawlen,int limit,
             int count,const B*plans,B*fits){
    int n=v.n;
    Deck y;
    int marked=0;
    for(int r=0;r<n;r++){
        y[r]=(v.D[r]&bit(v.q[r]))?v.q[r]:low(v.D[r]);
        marked+=y[r]!=v.q[r];
    }
    assert(marked<=v.k);
    State info[9][84];
    for(int h=0;h<v.H;h++){
        Deck d,prev,positions;
        copy_n(v.b,n,d.begin());
        for(int i=0;i<n;i++)positions[v.b[i]]=i;
        for(int a=frame;a<=rawlen;a++){
            int g=full[h*rawlen+a-1],r=find(d.begin(),d.begin()+n,g)-d.begin();
            assert(positions[g]==r);
            prev=d;
            for(int j=0;j<n;j++){
                d[j]=prev[v.s[j]];
                int z=v.inv[positions[j]];
                positions[j]=z==v.q[r]?y[r]:z==y[r]?v.q[r]:z;
            }
            swap(d[v.q[r]],d[y[r]]);
            assert(d[positions[g]]==g);
            info[h][a]=info[h][a-1];
            info[h][a].bank|=bit(r);
            info[h][a].land|=bit(positions[g]);
        }
    }
    // A simultaneous prefix needs only the union of each type of set.
    for(int i=0;i<count;i++){
        U bank=0,lands=0;
        for(int h=0;h<v.H;h++){
            const auto &p=info[h][plans[i*v.H+h]];
            bank|=p.bank;lands|=p.land;
        }
        if(!(bank&lands) && size(bank)<=limit)fits[i>>3]|=1<<(i&7);
    }
}
}
extern "C" int cover(int n,int H,int k,int cap,const B*b,const B*s,const B*q,const B*w,
                     double seconds,L*out,int frame,const B*full,int rawlen,int limit,
                     int count,const B*plans,B*fits){
    assert(rawlen<=83);
    Move table(n,s,q);
    Frontier v(table,n,H,k,cap,b,s,q,w,nullptr,seconds);
    int status;
    try{status=v.run(0,0,0);}
    catch(Cut&){status=-1;}
    if(!status)assert(v.splits+1==v.dead);
    if(status==1)project(v,frame,full,rawlen,limit,count,plans,fits);
#ifdef DUAL
    if(status==1)dual(v,frame,full,rawlen,limit,count,plans,fits);
#endif
    out[0]=v.splits;out[1]=v.dead;out[2]=v.best;out[3]=v.bankN;
    return status;
}
