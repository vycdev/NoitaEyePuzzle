// Second check of the independent-index menu. All positions physical.
// No dependencies on the first implementation.
#include <algorithm>
#include <array>
#include <cassert>
#include <map>
#include <string>
#include <vector>
using namespace std;
namespace{
using Byte=unsigned char;
using Mask=unsigned __int128;
inline Mask flag(int i){return Mask(1)<<i;}
inline int which(Mask x){return uint64_t(x)?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
using Deck=array<Byte,83>;
struct Request{int h,t,r,dest;};
struct Alternative{Mask bank,ban;};
struct Cap{};
struct Replay{
    int n,H,L;
    const Byte*b,*s,*q,*w;
    Deck pos{},where{};
    int ref[9][16]{};
    vector<Request> order;
    vector<Deck> taps;
    vector<pair<int,int>> conflicts;
    int peak=0,steps=0;
    long long joined=0;
    const Byte *row(int i)const{return w+i*L;}
    Replay(int n,int H,int L,const Byte* b,const Byte* s,const Byte*q,const Byte*w):
        n(n),H(H),L(L),b(b),s(s),q(q),w(w){
        for(int x=0;x<n;x++){
            pos[x]=find(s,s+n,x)-s;
            where[x]=find(b,b+n,x)-b;
        }
        // Literal default decks. Each cell has the same reset.
        Deck d{};
        copy(b,b+n,d.begin());
        map<string,int> owners;
        for(int t=0;t<L;t++){
            auto old=d;
            for(int j=0;j<n;j++) d[j]=old[s[j]];
            for(int h=0;h<H;h++){
                string head(reinterpret_cast<const char*>(row(h)),t+1);
                int g=row(h)[t];
                auto [it,newrow]=owners.emplace(head,int(order.size()));
                ref[h][t]=it->second;
                if(newrow) order.push_back({h,t,int(find(old.begin(),old.begin()+n,g)-old.begin()),
                                                int(find(d.begin(),d.begin()+n,g)-d.begin())});
            }
        }
        for(int i=0;i<int(order.size());i++) for(int j=0;j<int(order.size());j++)
            if(order[i].dest==order[j].r) conflicts.emplace_back(i,j);
        for(int c=0;c<n;c++) for(int a=0;a<n;a++){
            Deck tap{};
            int at=c;
            for(int r=0;r<n;r++){
                tap[r]=q[at];
                at+=a;
                if(at>=n) at-=n;
            }
            taps.push_back(tap);
        }
    }
    // A bit is set iff this endpoint cannot by itself touch any card
    // relevant to the default failure, up to and including the landing.
    string signature(const Deck&tap){
        bool exists[145]{},fixed[145]{};
        for(int h=0;h<H;h++){
            Deck d{};
            copy(b,b+n,d.begin());
            bool touched[83]{};
            for(int t=0;t<L;t++){
                int g=row(h)[t];
                if(touched[g]) break;
                int id=ref[h][t];
                int r=order[id].r;
                assert(d[r]==g);
                auto old=d;
                for(int j=0;j<n;j++) d[j]=old[s[j]];
                int card=d[tap[r]];
                exists[id]=true;
                fixed[id]=card!=g;
                touched[card]=true;
            }
        }
        string out((conflicts.size()+7)/8,0);
        int k=0;
        for(auto [i,j]:conflicts){
            if(fixed[i] && exists[j]) out[k/8]|=char(1<<(k%8));
            k++;
        }
        return out;
    }
    bool collision(const Deck&A,const Deck&B){
        Mask earlier[145];
        Mask bank=0,landing=0;
        int e=0;
        for(auto [h,t,r,dest]:order){
            Mask slots=flag(where[row(h)[t]]);
            for(int j=0;j<t;j++){
                Mask moved=0;
                for(Mask u=slots;u;u&=u-1) moved|=flag(pos[which(u)]);
                slots=moved;
                for(Mask u=earlier[ref[h][j]];u;u&=u-1){
                    int y=which(u);
                    if(moved&flag(A[y])) slots|=flag(B[y]);
                    if(moved&flag(B[y])) slots|=flag(A[y]);
                }
            }
            earlier[e++]=slots;
            if(slots==flag(r)){
                bank|=slots;
                if(A[r]==B[r] || (A[r]!=dest && B[r]!=dest)) landing|=flag(dest);
                if(bank&landing) return true;
            }
        }
        return false;
    }
    void split(){if(steps==500000) throw Cap{};steps++;}
    void paths(const Deck&A,const Deck&B,const Byte *row,int t,const Deck&d,Mask bank,Mask ban,
               vector<Alternative>&out){
        int r=find(d.begin(),d.begin()+n,row[t])-d.begin();
        if(ban&flag(r)) return;
        bank|=flag(r);
        Deck after{};
        for(int j=0;j<n;j++) after[j]=d[s[j]];
        int x=A[r],y=B[r];
        bool both=x!=y && (find(row+t,row+L,after[x])!=row+L || find(row+t,row+L,after[y])!=row+L);
        if(both) split();
        for(int k=0;k<=both;k++){
            if(k) swap(after[x],after[y]);
            int dst=find(after.begin(),after.begin()+n,row[t])-after.begin();
            if(bank&flag(dst)) continue;
            if(t+1==L) out.push_back({bank,ban|flag(dst)});
            else paths(A,B,row,t+1,after,bank,ban|flag(dst),out);
        }
    }
    bool join(const vector<vector<Alternative>>&sets,int i,Mask bank,Mask ban){
        if(i==int(sets.size())) return true;
        bool first=true;
        for(auto item:sets[i]){
            if((bank&item.ban)||(ban&item.bank)) continue;
            if(!first) split();
            first=false;
            if(join(sets,i+1,bank|item.bank,ban|item.ban)) return true;
        }
        return false;
    }
    bool possible(const Deck&A,const Deck&B){
        Deck d{};
        copy(b,b+n,d.begin());
        vector<vector<Alternative>> sets;
        for(auto req:order) if(req.t==L-1){
            auto &v=sets.emplace_back();
            paths(A,B,row(req.h),0,d,0,0,v);
            if(v.empty()) return false;
        }
        sort(sets.begin(),sets.end(),[](auto&x,auto&y){return x.size()<y.size();});
        return join(sets,0,0,0);
    }
    void decide(const Deck&A,const Deck&B,long long *z){
        if(collision(A,B)){z[1]++;return;}
        steps=0;
        try{
            if(possible(A,B)) z[3]++;
            else z[2]++;
        }catch(Cap&){z[4]++;}
        peak=max(peak,steps);
        joined+=steps;
    }
    void all(long long *z){
        map<string,vector<int>> groups;
        for(int t=0;t<int(taps.size());t++) groups[signature(taps[t])].push_back(t);
        if(!conflicts.empty()) z[0]++;
        else decide(taps[0],taps[0],z);
        for(auto i=groups.begin();i!=groups.end();i++) for(auto j=i;j!=groups.end();j++){
            bool rejected=false;
            for(size_t k=0;k<i->first.size();k++)
                if(i->first[k]&j->first[k]){rejected=true;break;}
            if(rejected){
                long long w=i->second.size();
                z[0]+=i==j?w*(w-1)/2:w*j->second.size();
                continue;
            }
            for(int x:i->second) for(int y:j->second)
                if(i!=j||x<y) decide(taps[x],taps[y],z);
        }
        z[5]=groups.size();z[6]=peak;z[7]=joined;
    }
};
}
extern "C" int recheck(int n,int H,int L,const Byte*b,const Byte*s,const Byte*q,const Byte*w,
                       long long *z,int a,int c){
    Replay p(n,H,L,b,s,q,w);
    if(a<0){p.all(z);return 1;}
    // For practice controls require the *specified* pair in every
    // stage, without furnishing any of its positions or marks.
    const auto &x=p.taps[a/n+(a%n)*n],&y=p.taps[c/n+(c%n)*n];
    auto l=p.signature(x),r=p.signature(y);
    for(size_t i=0;i<l.size();i++) if(l[i]&r[i]) return 0;
    if(p.collision(x,y)) return 0;
    return p.possible(x,y);
}
