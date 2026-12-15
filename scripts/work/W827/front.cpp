// Follow-up 1. Find the longest simultaneous prefix without any bank-size cap.
// Assign a read only when every path through the current partner domains
// gives the same successive positions. Take forced reads out of panel order.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <map>
#include <utility>
#include <vector>
namespace {
using namespace std;
using B=uint8_t;
using U=unsigned __int128;
using L=long long;
constexpr int N=83,T=143;
using Deck=array<B,N>;
U bit(int i){return U(1)<<i;}
int low(U x){assert(x);return uint64_t(x)?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
int size(U x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
struct Cut{};
struct Move{
    // Physical preimages of landing slots. For a queried card, its position
    // stays the same as after the bare gather for all partners in "usual".
    U bad[N][N]{},usual[N][N]{};
    B dst[N][N][N];
    Move(int n,const B*s,const B*q){
        for(int r=0;r<n;r++){
            for(int j=0;j<n;j++){
                Deck d;
                copy_n(s,n,d.begin());
                swap(d[q[r]],d[j]);
                for(int i=0;i<n;i++){
                    dst[r][d[i]][j]=i;
                    if(s[i]==d[i])usual[r][d[i]]|=bit(j);
                    if(d[i]==r)bad[r][i]|=bit(j);
                }
            }
        }
    }
};
struct Event{int h,t,g,parent;};
struct Frontier{
    const Move &mov;
    int n,H,k,cap,target=0;
    const B *b,*s,*q,*w,*guide;
    clock_t end;
    vector<Event> events;
    int id[9][T],read[9*T],best=0;
    int attained[9*T],num=0;
    Deck inv{},pos{};
    U all,D[N];
    vector<pair<int,U>> saved;
    L splits=0,dead=0,visits=0,late=0,byK=0,byD=0,ready=0,marks=0,bankN=0;
    Frontier(const Move&M,int n,int H,int k,int cap,const B*b,const B*s,const B*q,const B*w,
             const B*g,double seconds)
    :mov(M),n(n),H(H),k(k),cap(cap),b(b),s(s),q(q),w(w),guide(g),
     end(clock()+seconds*CLOCKS_PER_SEC),all(bit(n)-1){
        fill_n(read,9*T,-1);
        for(int i=0;i<n;i++){inv[s[i]]=i;pos[b[i]]=i;D[i]=all;}
        map<pair<int,int>,int> edges;
        for(int t=0;t<T;t++)for(int h=0;h<H;h++)if(t<w[T*h]){
            int g=w[T*h+t+1],parent=t?id[h][t-1]:-1;
            auto [i,added]=edges.emplace(make_pair(parent,g),int(events.size()));
            if(added)events.push_back({h,t,g,parent});
            id[h][t]=i->second;
            target=t+1;
        }
    }
    void restore(size_t m,int num0){
        while(saved.size()>m){
            auto [r,d]=saved.back();saved.pop_back();D[r]=d;
        }
        while(num>num0)read[attained[--num]]=-1;
    }
    bool narrow(int r,U keep,int& a){
        U old=D[r],v=old&keep;
        if(!v){byD++;return false;}
        if(old==v)return true;
        saved.emplace_back(r,old);
        D[r]=v;
        if((old^v)&bit(q[r])){
            if(++a>k){
                int actual=0;
                for(int j=0;j<n;j++)actual+=!(D[j]&bit(q[j]));
                assert(actual==a);byK++;return false;
            }
        }
        return true;
    }
    bool put(int x,U& bank,int& a){
        if(bank&bit(x))return true;
        bank|=bit(x);
#ifdef OVERLAP
        return propagate(bank,a);
#else
        U keep=D[x];
        for(U left=bank;left;left&=left-1){
            int r=low(left);
            // bad is from literal decks. Compare the inverse slot formula.
            int z=inv[r];
            U bad=z==q[r]?bit(x):x==q[r]?bit(z):x==z?all^bit(z):0;
            assert(mov.bad[r][x]==bad);
            if(!narrow(r,~bad,a))return false;
            keep&=~mov.bad[x][r];
        }
        return narrow(x,keep,a);
#endif
    }
    void verify(int len){
        int count=0;
        Deck y;
        for(int r=0;r<n;r++){
            y[r]=D[r]&bit(q[r])?q[r]:low(D[r]);
            count+=y[r]!=q[r];
        }
        assert(count<=k);
        U readers=0,land=0;
        for(int h=0;h<H;h++){
            Deck d,prev;
            copy_n(b,n,d.begin());
            for(int t=0;t<min(len,int(w[h*T]));t++){
                int r=read[id[h][t]],g=w[h*T+t+1];
                assert(r>=0 && d[r]==g);
                readers|=bit(r);
                prev=d;
                for(int i=0;i<n;i++)d[i]=prev[s[i]];
                swap(d[q[r]],d[y[r]]);
                land|=bit(find(d.begin(),d.begin()+n,g)-d.begin());
            }
        }
        assert(!(readers&land));
        best=len;marks=count;bankN=size(readers);
    }
    // Return a known reader or a genuine partition for an undecided read.
    int trace(int h,int t,int g,int a,int& row,U& branch){
        int x=pos[g];
        for(int i=0;i<t;i++){
            int r=read[id[h][i]],z=inv[x],anchor=q[r];
            U d=D[r];
            if(a==k && (d&bit(anchor)))d=bit(anchor);
            U normal=mov.usual[r][x];
            assert(normal==(z==anchor?bit(anchor):all^bit(z)));
            if((d&(d-1)) && (d&~normal)){
                row=r;
                branch=normal&d;
                if(!branch)branch=bit(low(d));
                assert(d==D[r] && branch && (d^branch));
                return -1;
            }
            int next=mov.dst[r][x][low(d)];
            if(d&(d-1))assert(!(d&~normal) && next==z);
            else assert(next==(z==anchor?low(d):z==low(d)?anchor:z));
            x=next;
        }
        return x;
    }
#ifdef TERMINAL
#include "terminal.hpp"
#ifdef OVERLAP
#include "overlap.hpp"
#endif
#endif
    bool run(int head,U bank,int a){
        if(!(splits&8191) && clock()>end)throw Cut{};
        for(;;){
            while(head<int(events.size()) && read[head]>=0)head++;
            int now=head==int(events.size())?target:events[head].t;
#ifdef TERMINAL
#ifdef OVERLAP
            if(now==target)return complete(bank,a);
            if(!propagate(bank,a)){dead++;return false;}
#else
            if(now==target){verify(now);return true;}
#endif
            if(a+1>=k){
                bool fixed=true;
                for(int r=0;r<n;r++){
                    if(D[r]&bit(q[r]))chosen[r]=q[r];
                    else if(D[r]&(D[r]-1)){fixed=false;break;}
                    else chosen[r]=low(D[r]);
                }
                if(fixed){
                    if(terminal(head,bank,a))return true;
                    dead++;return false;
                }
            }
#else
            if(now>best)verify(now);
            if(now==target)return true;
#endif
            // Only reads through best+1 matter for improving the incumbent.
            // Newly forced later reads can constrain an earlier ambiguous row.
            int row=-1,score=0;
            U branch=0;
            int firstCount=num;
            for(int j=head;j<int(events.size()) && events[j].t<=best;j++){
                if(read[j]>=0)continue;
                auto [h,t,g,parent]=events[j];
                if(parent>=0 && read[parent]<0)continue;
                visits++;
                int r=-1;U p=0;
                int x=trace(h,t,g,a,r,p);
                if(x<0){
                    int rank=1+(size(p)>1)*2+(!(D[r]&bit(q[r])));
                    if(rank>score){score=rank;row=r;branch=p;}
                    continue;
                }
                ready++;
                if(j!=head)late++;
                if(!put(x,bank,a)){dead++;return false;}
                read[j]=x;
                attained[num++]=j;
            }
            if(firstCount!=num)continue;
            assert(row>=0);
            U other=D[row]^branch;
            assert(branch && other && !(branch&other) && (branch|other)==D[row]);
            if(guide && (other&bit(guide[row])))swap(branch,other);
            if(splits>=cap)throw Cut{};
            ++splits;
            auto m=saved.size();
            int base=num;
            for(U group:{branch,other}){
                int c=a;
                if(narrow(row,group,c)){
                    if(run(head,bank,c))return true;
                }else dead++;
                restore(m,base);
            }
            return false;
        }
    }
};
}
extern "C" int frontier(int n,int H,int k,int cap,const B*b,const B*s,const B*q,const B*w,
                         const B*guide,double seconds,L*out){
    Move table(n,s,q);
    Frontier v(table,n,H,k,cap,b,s,q,w,guide,seconds);
#ifdef TERMINAL
    v.best=v.target; // full decision, not prefix optimization
#endif
    int status;
    try{status=v.run(0,0,0);}
    catch(Cut&){status=-1;}
    if(!status)assert(v.splits+1==v.dead);
#ifdef TERMINAL
    assert(status!=0 || v.dead==v.byK+v.byD+v.leaves);
    out[10]=v.leaves;out[11]=v.probes;out[12]=v.blocks;out[13]=v.maxset;
#else
    assert(v.dead==v.byK+v.byD);
#endif
    out[0]=v.best;out[1]=v.splits;out[2]=v.dead;out[3]=v.byK;out[4]=v.byD;
    out[5]=v.visits;out[6]=v.late;out[7]=v.ready;out[8]=v.marks;out[9]=v.bankN;
    return status;
}
