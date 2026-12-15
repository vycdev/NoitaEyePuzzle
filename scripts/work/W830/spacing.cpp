// Unlimited inserted spaces. The supplied nonspaces form a contiguous substring.
#include <cstdint>
#include <cassert>
#include <algorithm>
#include <array>
#include <ctime>
#include <vector>
#include <numeric>
using namespace std;
using U=unsigned char;
using Deck=array<U,83>;
using Code=array<U,64>;
struct Tree {
    vector<Code> words;
    int N;
    Tree(const U *book,int len,int count,int depth,int route):N(depth){
        words.reserve(count);
        for(int i=0;i<count;++i){
            Code key{};
            int last[30]{},name[30]{},distinct=0;
            for(int j=0;j<N;++j){
                if(i+j==len){ key[j]=255; break; }
                int x=book[i+j];
                if(route){
                    key[j]=last[x]?j+1-last[x]:0;
                    last[x]=j+1;
                } else {
                    if(!name[x]) name[x]=++distinct;
                    key[j]=name[x];
                }
            }
            words.push_back(key);
        }
        sort(words.begin(),words.end());
    }
};
struct Capped{};
struct Record {
    const Tree &tr;
    int n;
    const U *wire;
    uint64_t *visits;
    double deadline;
    void hit(int t){
        if(((++visits[t])&65535)==0 && double(clock())/CLOCKS_PER_SEC>=deadline) throw Capped{};
    }
};
struct Position {
    Record &r;
    Deck shift[257]{},space{};
    int named[83]{},steps[2];
    Position(Record &r,const U *s,const U *q,int d,int e):r(r),steps{d,e}{
        for(int i=0;i<r.n;++i){space[q[i]]=i;shift[128][i]=i;}
        for(int h=1;h<=128;++h) for(int j=0;j<r.n;++j){
            shift[128-h][j]=s[shift[129-h][j]];
            shift[128+h][s[j]]=shift[127+h][j];
        }
    }
    void visit(int t,int l,int h,int i,int count,int blank,int displacement,const Deck &pos){
        r.hit(t);
        if(t==r.tr.N) return;
        auto &table=shift[128+displacement];
        int slot=table[pos[r.wire[t]]];
        if(slot==blank || (blank<0 && !named[slot])){
            Deck next{};
            for(int j=0;j<r.n;++j) next[j]=space[table[pos[j]]];
            visit(t+1,l,h,i,count,slot,0,next);
        }
        if(slot==blank) return;
        int old=named[slot];
        int code=old?old:count+1;
        auto &w=r.tr.words;
        auto left=lower_bound(w.begin()+l,w.begin()+h,code,[&](auto &v,int z){return v[i]<z;});
        if(left==w.begin()+h || (*left)[i]!=code) return;
        auto right=upper_bound(left,w.begin()+h,code,[&](int z,auto &v){return z<v[i];});
        named[slot]=code;
        for(int d:steps) visit(t+1,left-w.begin(),right-w.begin(),i+1,count+(!old),blank,displacement+d,pos);
        named[slot]=old;
    }
};
struct Gather {
    Record &r;
    int prev[83]{},gap=-1;
    Deck update[3]{};
    Gather(Record &r,const U *s,const U *q,int d,int e):r(r){
        for(int j=0;j<r.n;++j){
            update[2][j]=q[j];
            for(int k=0;k<2;k++){
                int x=j,num=k?e:d;
                for(int h=0;h<abs(num);h++) x=num<0?find(s,s+r.n,x)-s:s[x];
                update[k][j]=x;
            }
        }
    }
    void visit(int t,int l,int h,int i,const Deck &b){
        r.hit(t);
        if(t>=r.tr.N) return;
        int z=find(b.begin(),b.begin()+r.n,r.wire[t])-b.begin();
        int old=prev[z];
        if(z!=gap){
            int x=old?i+1-old:0;
            auto bound=[&](int v){
                int left=l,right=h;
                while(left<right){
                    int j=(left+right)/2;
                    if(r.tr.words[j][i]>=v) right=j;
                    else left=j+1;
                }
                return left;
            };
            int lo=bound(x),hi=bound(x+1);
            if(lo<hi){
                prev[z]=i+1;
                for(int k=0;k<2;++k){
                    Deck next{};
                    for(int j=0;j<r.n;j++) next[j]=b[update[k][j]];
                    visit(t+1,lo,hi,i+1,next);
                }
                prev[z]=old;
            }
        }
        if(z==gap || (gap<0 && !old)){
            int prior=gap;
            gap=z;
            Deck next{};
            for(int j=0;j<r.n;j++) next[j]=b[update[2][j]];
            visit(t+1,l,h,i,next);
            gap=prior;
        }
    }
};
extern "C" Tree *tree(const U *text,int L,int count,int N,int route){return new Tree(text,L,count,N,route);}
extern "C" void release(Tree *t){delete t;}
extern "C" int masked(Tree *t,int route,const U *b,const U *s,const U *q,int n,int d,int e,
                      const U *wire,uint64_t *visits,double left){
    Record r{*t,n,wire,visits,double(clock())/CLOCKS_PER_SEC+left};
    Deck root{};
    try {
        if(route==0){
            Position p(r,s,q,d,e);
            for(int j=0;j<n;++j) root[b[j]]=j;
            p.visit(0,0,t->words.size(),0,0,-1,0,root);
        } else {
            Gather g(r,s,q,d,e);
            copy_n(b,n,root.data());
            g.visit(0,0,t->words.size(),0,root);
        }
    } catch (Capped &) {return 1;}
    return 0;
}
