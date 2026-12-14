// Test free wordwise options, with an optional global limit on distinct slopes.
// A uses next-hit edges constructed on demand by scanning the inverse table.
// B uses pretranslated rows and a stack. Calculate each options' exits together.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <vector>
#include <ctime>
using namespace std;
using u8=uint8_t;
using Z=unsigned __int128;
constexpr int N=82, H=136;
static Z bit(int v){return Z(1)<<v;}
static int size_of(Z x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
static int lowest(Z x){
    return uint64_t(x)?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);
}

struct Step {Z mask; int next; int stamp;};
struct Node {Z used, extra; int panel,b;};
struct Search{
    int m,h,n,opts,base,limit,budget,space;
    const u8 *len,*y,*maps,*key,*index;
    vector<Step> memo;
    vector<u8> position;
    long long nodes;
    Z all,free_set;
    bool defer;
    Step get(int p,int b,int i){
        Step& e=memo[(p*h+b)*opts+i];
        if(e.stamp!=space+1){
            auto tab=maps+(index[i]*h+b)*m;
            Z letters=0;
            int t=b;
            while(t<len[p]){
                int a=tab[y[p*h+t]]-key[i*h+t-b];
                if(a<0) a+=m;
                ++t;
                if(a==space) break;
                letters|=bit(a);
            }
            e={letters,t,space+1};
        }
        return e;
    }
    int visit(int p,int b,Z used,Z extras){
        if(b==len[p]){
            if(++p==n) return 1;
            b=0;
        }
        if(nodes>=budget) return -1;
        ++nodes;
        Z set=size_of(extras)==limit?free_set|extras:all;
        Node prior[128];
        int taken=0;
        while(set){
            int i=lowest(set);
            set&=set-1;
            Step e=get(p,b,i);
            Z next=used|e.mask;
            if(size_of(next)>=capacity) continue;
            Z more=i<base || (defer && !e.mask)?extras:extras|bit(i);
            bool redundant=false;
            for(int j=0;j<taken;j++)
                if(prior[j].b==e.next && prior[j].extra==more && !(prior[j].used&~next)){
                    redundant=true;break;
                }
            if(redundant) continue;
            prior[taken++]={next,more,p,e.next};
        }
        sort(prior,prior+taken,[=](const Node& l,const Node& r){
            return size_of(l.used^used)*(r.b-b)<size_of(r.used^used)*(l.b-b);
        });
        for(int i=0;i<taken;i++){
            int yes=visit(p,prior[i].b,prior[i].used,prior[i].extra);
            if(yes) return yes;
        }
        return 0;
    }
    int capacity;
    // Forward options => code via original shuffle and sorted positions,
    // straight scan to a hit, without using A's exit table.
    int stack_search(){
        vector<Node> pending={{0,0,n-1,0}};
        while(!pending.empty()){
            Node now=pending.back();
            pending.pop_back();
            if(nodes>=budget) return -1;
            ++nodes;
            int p=now.panel,b=now.b;
            Step* row=&memo[(p*h+b)*opts];
            if(row->stamp!=space+1){
                for(int i=0;i<opts;i++){
                    const u8* tab=maps+(index[i]*h+b)*m;
                    const u8* codes=key+i*h;
                    Z letters=0;
                    int j=0;
                    for(;j<len[p]-b;j++){
                        int value=y[p*h+b+j];
                        if(tab[(space+codes[j])%m]==value){++j;break;}
                        int r=position[tab-maps+value];
                        letters|=bit((m+r-codes[j])%m);
                        if(size_of(letters)>=capacity) break;
                    }
                    row[i]={letters,b+j,space+1};
                }
            }
            Z candidate=all;
            if(size_of(now.extra)>=limit) candidate=now.extra|free_set;
            auto old=pending.size();
            while(candidate){
                int i=lowest(candidate);
                candidate^=bit(i);
                Step e=row[i];
                if(size_of(now.used|e.mask)>=capacity) continue;
                Z extra=(defer && !e.mask)?now.extra:now.extra|(bit(i)&~free_set);
                int q=p-(e.next==len[p]);
                if(q<0) return 1;
                Node add={now.used|e.mask,extra,q,q==p?e.next:0};
                if(none_of(pending.begin()+old,pending.end(),[&](Node prev){
                    return prev.panel==add.panel && prev.b==add.b && prev.extra==extra &&
                        (prev.used|add.used)==add.used;
                })) pending.push_back(add);
            }
            sort(pending.begin()+old,pending.end(),[&](Node l,Node r){
                int dl=(l.panel==p?l.b:len[p])-b, dr=(r.panel==p?r.b:len[p])-b;
                return size_of(l.used&~now.used)*dr>size_of(r.used&~now.used)*dl;
            });
        }
        return 0;
    }
};

extern "C" void change(int method,int m,int h,int n,const u8* lens,const u8* y,
                       const u8* tables,int opts,int base,int limit,const u8* keys,
                       const u8* index,int capacity,int budget,int* results){
    assert(opts<128 && h<=H && m<=N);
    Search w{};
    w.m=m; w.h=h; w.n=n; w.opts=opts; w.base=base; w.limit=limit;
    w.budget=budget; w.len=lens; w.y=y; w.maps=tables; w.key=keys; w.index=index;
    w.memo.resize(h*n*opts);
    if(method){
        int len=h*m*(1+*max_element(index,index+opts));
        w.position.resize(len);
        for(int j=0;j<len;j+=m)
            for(int i=m-1;i>=0;i--) w.position[j+tables[j+i]]=i;
    }
    w.free_set=bit(base)-1;
    w.all=bit(opts)-1;
    w.defer=limit>0;
    for(int q=base+1;q<opts;q++)
        if(index[q]!=index[base] || keys[h*q]!=keys[h*base]) w.defer=false;
    w.capacity=capacity;
    for(int s=0;s<m;++s){
        w.space=s;
        w.nodes=0;
        results[2*s]=method?w.stack_search():w.visit(0,0,0,0);
        results[2*s+1]=w.nodes;
    }
}
