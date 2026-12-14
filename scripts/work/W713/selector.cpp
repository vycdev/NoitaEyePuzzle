// W713 binary selector: homogeneous equations with a branch on a
// binary feature of one argument. Rollback echelon form. The two
// traversals do NOT exchange any matrices, assignments or branch results.
#include <cstdint>
#include <cassert>
#include <ctime>
#include <algorithm>
#include <numeric>
#include <vector>
#include <array>
using namespace std;
using u64=uint64_t;
using Mask=unsigned __int128;
static Mask bit(int i){return Mask(1)<<i;}
static int high(Mask x){
    return u64(x>>64)?127-__builtin_clzll(x>>64):63-__builtin_clzll(x);
}

template<int q> struct Block {
    Mask pos=0,neg=0;
    Mask any()const{return q==2?pos:pos|neg;}
    bool operator==(const Block &v)const{
        return pos==v.pos && (q==2 || neg==v.neg);
    }
    void flip(){
        if constexpr(q==3)swap(pos,neg);
    }
    void add(Block b){
        if constexpr(q==2)pos^=b.pos;
        else{
            Mask u=~(pos|neg),v=~(b.pos|b.neg);
            Mask x=(pos&v)|(b.pos&u)|(neg&b.neg);
            neg=(neg&v)|(b.neg&u)|(pos&b.pos);
            pos=x;
        }
    }
};
enum {GATE=0,SIGN=1,TABLE=2};
struct Event {int clk,tag,other;};
struct Ref {int tag,h,sign;};
struct BudgetExceeded{};
template<int q,bool audit> struct Test {
    static constexpr int N=audit?3:2;
    using B=Block<q>;
    using Row=array<B,N>;
    int m,nt,law,limit;
    double deadline;
    vector<Event> groups[82];
    vector<int> order,used;
    vector<int> clocks;
    Row piv[N*128]{};
    Ref first[136];
    int trank=0,deepest=0,closed=0,nodes=0;
    u64 digest=0;
    int *fixed;
    Test(int m0,int nt0,int law0,int cap,double seconds,int length,const int *raw,int *fixed0):
        m(m0),nt(nt0),law(law0),limit(cap),deadline(double(clock())/CLOCKS_PER_SEC+seconds),fixed(fixed0){
        assert(m<=82 && nt<=136 && (law==TABLE?3:2)*m+(audit?nt:0)<=128*N);
        for(int t=0;t<nt;t++)first[t]={-1,-1,0};
        for(int j=0;j<length;j++){
            const int *e=raw+4*j;
            groups[e[2]].push_back({e[0],e[1],e[3]});
        }
        for(int i=0;i<m;i++)if(!groups[i].empty()){
            order.push_back(i);
            if(audit)reverse(groups[i].begin(),groups[i].end());
        }
        stable_sort(order.begin(),order.end(),[&](int i,int j){return groups[i].size()>groups[j].size();});
        clocks.reserve(nt);used.reserve(128*N);
    }
    static void put(Row &v,int i,int sign){
        B a;
        if(q==2 || sign>0)a.pos=bit(i%128);
        else a.neg=bit(i%128);
        v[i/128].add(a);
    }
    void insert(Row r){
        for(int w=N-1;w>=0;--w){
            while(Mask z=r[w].any()){
                int b=high(z),idx=128*w+b;
                Row &p=piv[idx];
                bool minus=(q==3 && (r[w].neg&bit(b)));
                if(!p[w].any()){
                    if(minus) for(int j=0;j<=w;j++)r[j].flip();
                    p=r;
                    used.push_back(idx);
                    trank+=idx<m;
                    return;
                }
                for(int j=0;j<=w;j++){
                    B t=p[j];
                    if(q==3 && !minus)t.flip();
                    r[j].add(t);
                }
            }
        }
    }
    void assign(int i,int value){
        for(auto e:groups[i]){
            int enabled=law!=GATE || value;
            int sign=law==SIGN && value?-1:1;
            int h=e.other+(law==TABLE?value*m:0);
            Row r{};
            if constexpr(audit){
                // T + k + sign*H = 0, explicit key, history pivots
                // first, both T and H indices reversed.
                put(r,m-1-e.tag,1);
                put(r,m+e.clk,1);
                if(enabled)put(r,m+nt+(law==TABLE?2*m:m)-1-h,sign);
            }else{
                Ref &ref=first[e.clk];
                if(ref.tag<0){
                    ref={e.tag,h,enabled?sign:0};
                    clocks.push_back(e.clk);
                    continue;
                }
                put(r,e.tag,1); put(r,ref.tag,-1);
                if(enabled)put(r,m+h,-sign);
                if(ref.sign)put(r,m+ref.h,ref.sign);
            }
            insert(r);
        }
    }
    bool impossible(){
        int maximum=(m+q-1)/q;
        if(trank<maximum)return false;
        // Exact signatures in the basis of free T coordinates. In
        // particular a tag coordinate with no incidence remains free.
        B val[82];
        int table[256]={},freq[82]={};
        for(int i=0;i<m;i++){
            B r=piv[i][0],v;
            if(!r.any())v.pos=bit(i);
            else{
                Mask rest=r.any()^bit(i);
                while(rest){
                    int j=high(rest);
                    B a=val[j];
                    if(q==3 && (r.pos&bit(j)))a.flip();
                    v.add(a);
                    rest^=bit(j);
                }
            }
            val[i]=v;
            u64 h=u64(v.pos)^u64(v.pos>>64)^u64(v.neg)*13^u64(v.neg>>64)*37;
            unsigned u=(h*0x9e3779b97f4a7c15ULL)>>56;
            while(table[u] && !(val[table[u]-1]==v)) u=(u+1)&255;
            if(!table[u])table[u]=i+1;
            if(++freq[table[u]-1]>maximum) return true;
        }
        return false;
    }
    bool traverse(int level){
        if(nodes>=limit)throw BudgetExceeded();
        if(!(nodes%4096) && double(clock())/CLOCKS_PER_SEC>deadline)throw BudgetExceeded();
        ++nodes;
        deepest=max(deepest,level);
        bool stop=impossible();
        digest=digest*6364136223846793005ULL+2*level+stop;
        if(stop){closed++;return true;}
        if(level==(int)order.size())return false;
        int i=order[level];
        int low=fixed?fixed[i]:0;
        int hi=fixed?fixed[i]+1:((level==0 && law!=GATE)?1:2);
        for(int value=low;value<hi;value++){
            auto base=used.size(),cb=clocks.size();
            assign(i,value);
            if(!traverse(level+1))return false;
            while(used.size()>base){
                int j=used.back();
                trank-=j<m;
                piv[j]={};used.pop_back();
            }
            while(clocks.size()>cb){
                first[clocks.back()].tag=-1;clocks.pop_back();
            }
        }
        return true;
    }
    int execute(u64 *out){
        int result;
        try{result=traverse(0);}
        catch(BudgetExceeded&){result=-1;}
        out[0]=nodes;out[1]=closed;out[2]=deepest;out[3]=digest;
        return result;
    }
};
extern "C" int check(int m,int q,int nt,int law,int cap,double seconds,int len,
                     int *events,int *fixed,int audit,u64 *out){
    if(q==2){
        if(audit)return Test<2,true>(m,nt,law,cap,seconds,len,events,fixed).execute(out);
        return Test<2,false>(m,nt,law,cap,seconds,len,events,fixed).execute(out);
    }
    if(audit)return Test<3,true>(m,nt,law,cap,seconds,len,events,fixed).execute(out);
    return Test<3,false>(m,nt,law,cap,seconds,len,events,fixed).execute(out);
}
