// Independent first-pass check. Make actual labelled gathers for every move.
// Trace a requested card through destination classes induced by those decks.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <vector>

namespace {
using U=unsigned __int128;
using B=unsigned char;
using namespace std;
U bit(int i){return U(1)<<i;}
int first(U u){assert(u);return uint64_t(u)?__builtin_ctzll(u):64+__builtin_ctzll(u>>64);}
int size(U u){return __builtin_popcountll(u)+__builtin_popcountll(u>>64);}
struct Limit{};
struct Event{int panel,time,card;};
struct Table {
    int n;
    const B *q;
    B to[83][83][83]; // reader, input, partner
    U same[83][83]{},bad[83][83]{};
    Table(int n,const B*s,const B*q):n(n),q(q){
        for(int r=0;r<n;r++){
            for(int j=0;j<n;j++){
                B d[83];
                copy_n(s,n,d);
                swap(d[j],d[q[r]]);
                for(int v=0;v<n;v++){
                    to[r][d[v]][j]=v;
                    if(d[v]==r)bad[r][v]|=bit(j);
                }
            }
            for(int x=0;x<n;x++){
                B *p=to[r][x];
                U seen=0;
                for(int j=0;j<n;j++){
                    if(p[j]==p[q[r]])same[r][x]|=bit(j);
                    seen|=bit(p[j]);
                }
                // Either n singleton classes or two classes, one exceptional partner.
                assert(size(seen)==n || (size(seen)==2 && size(same[r][x])==n-1));
            }
        }
    }
};
struct Check{
    const Table&t;
    const B *b,*input;
    int panels,best=0;
    vector<Event> events;
    B read[9][143]{};
    U allowed[83];
    vector<pair<int,U>> changes;
    int k,limit,cap;
    long long splits=0,dead=0,queries=0;
    clock_t end;
    Check(const Table&t,int h,const B*b,const B*w,int k,int limit,int cap,double seconds)
    :t(t),b(b),input(w),panels(h),k(k),limit(limit),cap(cap),end(clock()+seconds*CLOCKS_PER_SEC){
        fill_n(allowed,t.n,bit(t.n)-1);
        for(int a=0;a<143;a++)for(int i=0;i<h;i++)if(a<w[i*143])
            events.push_back({i,a,w[i*143+1+a]});
    }
    bool narrow(int r,U mask,int& count){
        U was=allowed[r],next=was&mask;
        if(!next)return false;
        if(next!=was){
            changes.emplace_back(r,was);
            allowed[r]=next;
            if((was^next)&bit(t.q[r]))count++;
        }
        return count<=k;
    }
    void lower(int a){
        // Use any remaining partner, preferring identity. The domains
        // already enforce the full bank and each queried position.
        B y[83];int count=0;
        for(int r=0;r<t.n;r++){
            y[r]=allowed[r]&bit(t.q[r])?t.q[r]:first(allowed[r]);
            count+=y[r]!=t.q[r];
        }
        assert(count<=k);
        U bank=0,land=0;
        for(int h=0;h<panels;h++){
            B deck[83],prev[83];
            copy_n(b,t.n,deck);
            for(int i=0;i<min(a,int(input[h*143]));i++){
                int x=read[h][i],g=input[h*143+1+i];
                assert(deck[x]==g);
                bank|=bit(x);
                copy_n(deck,t.n,prev);
                for(int j=0;j<t.n;j++)deck[t.to[x][j][y[x]]]=prev[j];
                land|=bit(find(deck,deck+t.n,g)-deck);
            }
        }
        assert(!(bank&land) && size(bank)<=limit);
        best=a;
    }
    bool walk(int e,int start,int x,U bank,int count){
        for(;e<int(events.size());e++){
            auto [h,a,g]=events[e];
            if(a>best)lower(a);
            if(!start) x=find(b,b+t.n,g)-b;
            for(int i=start;i<a;i++){
                ++queries;
                int r=read[h][i],anchor=t.q[r];
                U d=allowed[r];
                if(count==k && (d&bit(anchor))) d=bit(anchor);
                U identity=t.same[r][x];
                if((d&(d-1)) && (d&~identity)){
                    // Split off one physical class or one singleton.
                    U part=identity&d;
                    if(size(identity)==1 && !part)part=bit(first(d));
                    assert(part && (d^part) && d==allowed[r]);
                    if(splits==cap || (!(splits&8191) && clock()>end))throw Limit{};
                    ++splits;
                    auto old=changes.size();
                    for(U group:{part,d^part}){
                        int c=count;
                        if(narrow(r,group,c)){
                            if(walk(e,i,x,bank,c))return true;
                        }else dead++;
                        while(changes.size()>old){
                            auto [row,domain]=changes.back();
                            changes.pop_back();
                            allowed[row]=domain;
                        }
                    }
                    return false;
                }
                x=t.to[r][x][first(d)];
            }
            start=0;
            read[h][a]=x;
            if(bank&bit(x))continue;
            bank|=bit(x);
            if(size(bank)>limit){dead++;return false;}
            U mask=allowed[x];
            for(U rest=bank;rest;rest&=rest-1){
                int y=first(rest);
                mask&=~t.bad[x][y];
                if(!narrow(y,~t.bad[y][x],count)){dead++;return false;}
            }
            if(!narrow(x,mask,count)){dead++;return false;}
        }
        return true;
    }
};
}
extern "C" int chronological(int n,int h,const B*b,const B*s,const B*q,const B*w,
                             int k,int limit,int cap,double seconds,long long*out){
    Table table(n,s,q);
    Check c(table,h,b,w,k,limit,cap,seconds);
    int status;
    try{status=c.walk(0,0,0,0,0);}
    catch(Limit&){status=-1;}
    if(!status)assert(c.dead==c.splits+1);
    out[0]=c.splits;out[1]=c.dead;out[2]=c.queries;out[3]=c.best;
    return status;
}
