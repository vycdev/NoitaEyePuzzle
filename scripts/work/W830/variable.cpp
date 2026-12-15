// Follow-up 8. Necessary reader sets, fixed per character, with both
// space directions and any nonspace displacement in {-2,-1,0,1,2}.
#include "../W798/banks.hpp"
#include <ctime>
#include <numeric>
using namespace std;
namespace change {
using Deck=array<Byte,83>;
using Domain=array<Wide,30>;
struct Timeout {};
struct Input {
    const Byte *wire,*t=nullptr;
    int a,n,N;
    uint64_t count=0;
    double end;
    void tick(){
        if(((++count)&32767)==0 && double(clock())/CLOCKS_PER_SEC>=end) throw Timeout{};
    }
};
struct Paths {
    Input &v;
    Byte shift[257][83]{},move[2][83]{};
    // Consecutive slots S^j(x), j=0..width. A full cycle saturates.
    Wide arc[83][83]{};
    Paths(Input &v,const Byte *s,const Byte *q):v(v){
        for(int i=0;i<v.n;i++){
            shift[128][i]=i;
            move[0][q[i]]=i;move[1][i]=q[i];
            int x=i;
            Wide mask=0;
            for(int j=0;j<v.n;++j){arc[i][j]=(mask|=bit(x));x=s[x];}
        }
        for(int h=1;h<=128;++h) for(int j=0;j<v.n;j++){
            shift[128+h][s[j]]=shift[127+h][j];
            shift[128-h][j]=s[shift[129-h][j]];
        }
    }
    bool check(int i,const Deck &pos,const Domain &bank,int r){
        v.tick();
        if(i==v.N) return true;
        int j=i;
        while(j<v.N && v.t[j]!=v.a-1) ++j;
        int bound=j==v.N?0:2*(j-i);
        for(int h=-bound;h<=bound;++h){
            auto &p=shift[128+h];
            int slot=j==v.N?-1:p[pos[v.wire[j]]];
            if(j<v.N && r>=0 && r!=slot) continue;
            Domain next=bank;
            bool ok=true;
            for(int k=i;k<j;k++){
                int l=-2*(k-i),u=-l;
                if(j<v.N){
                    l=max(l,h-2*(j-k));u=min(u,h+2*(j-k));
                }
                int base=shift[128+u][pos[v.wire[k]]];
                Wide mask=arc[base][min(v.n-1,u-l)];
                if(!(next[v.t[k]]&=mask)){ok=false;break;}
            }
            if(!ok) continue;
            if(j+1>=v.N) return true;
            Deck to{};
            for(auto &q:move){
                for(int g=0;g<v.n;g++) to[g]=q[p[pos[g]]];
                if(check(j+1,to,next,slot)) return true;
            }
        }
        return false;
    }
};
struct Literal {
    Input &v;
    Deck gather[257]{},q[2]{};
    Literal(Input &v,const Byte *s,const Byte *z):v(v){
        for(int i=0;i<v.n;i++){
            q[0][i]=z[i];q[1][z[i]]=i;
            Byte x=i,y=i;
            for(int j=0;j<=128;j++){
                gather[128+j][i]=x;
                gather[128-j][i]=y;
                x=s[x];y=find(s,s+v.n,y)-s;
            }
        }
    }
    bool check(int start,const Deck &b,const Domain &old){
        v.tick();
        int last=start;
        int loc[64];
        for(;last<v.N;last++){
            loc[last]=find(b.begin(),b.begin()+v.n,v.wire[last])-b.begin();
            if(v.t[last]==v.a-1) break;
        }
        int limit=last==v.N?0:2*(last-start);
        for(int total=limit;total>=-limit;--total){
            Domain test=old;
            if(last<v.N){
                int r=gather[128-total][loc[last]];
                if(!(test[v.a-1]&=bit(r))) continue;
            }
            bool valid=true;
            for(int j=last-1;j>=start;--j){
                Wide feasible=0;
                for(int h=-2*(j-start);h<=2*(j-start);h++){
                    if(last<v.N && abs(total-h)>2*(last-j)) continue;
                    feasible|=bit(gather[128-h][loc[j]]);
                }
                if(!(test[v.t[j]]&=feasible)){valid=false;break;}
            }
            if(!valid) continue;
            if(last+1>=v.N) return true;
            for(int k:{1,0}){
                Deck next{};
                for(int j=0;j<v.n;++j) next[j]=b[gather[128+total][q[k][j]]];
                if(check(last+1,next,test)) return true;
            }
        }
        return false;
    }
};
}
extern "C" int variable(const Byte *b,const Byte *s,const Byte *q,int n,int a,const Byte *book,
                        const int *starts,int size,const Byte *w,int N,int route,Byte *out,
                        uint64_t *visits,double left){
    using namespace change;
    Input data{w,nullptr,a,n,N,0,double(clock())/CLOCKS_PER_SEC+left};
    Domain init;
    init.fill(bit(n)-1);
    Deck deck{};
    try {
        if(!route){
            Paths paths(data,s,q);
            for(int j=0;j<n;++j) deck[b[j]]=j;
            for(int i=0;i<size;++i){
                data.t=book+starts[i];
                out[i]=paths.check(0,deck,init,-1);
            }
        } else {
            Literal replay(data,s,q);
            copy_n(b,n,deck.data());
            for(int i=0;i<size;++i){
                data.t=book+starts[i];
                out[i]=replay.check(0,deck,init);
            }
        }
    } catch (Timeout &) {return 1;}
    *visits=data.count;
    return 0;
}
