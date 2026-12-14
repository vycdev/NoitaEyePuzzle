// Independent full-offset reference. Physical 83-card tapes; no modular differences,
// prefix trie, or augmenting paths. Only used on the two 32-character crib tests.
#include <cstdint>
#include <cassert>
#include <algorithm>
#include <vector>
using namespace std;
using Byte=unsigned char;

struct Tape {
    Byte card[83], slot;
    int deal(int &head,int previous) const {
        if(card[head]==previous) head++;
        // Max. two cards/step x 32 steps, so wrap is never needed.
        assert(head<83);
        return card[head++];
    }
};
struct Path {
    const Tape *tape;
    int head;
};
struct Options {
    int count=0;
    Path list[4];
    void advance(int prev,int card){
        int n=0;
        for(int i=0;i<count;i++){
            Path p=list[i];
            if(p.tape->deal(p.head,prev)==card) list[n++]=p;
        }
        count=n;
    }
    bool alternate(int natural) const {
        for(int i=0;i<count;i++) if(list[i].tape->slot!=natural) return true;
        return false;
    }
};
struct Graph {
    int parent[83];
    bool used[83]={};
    int head(int x){
        if(parent[x]<0) return x;
        return parent[x]=head(parent[x]);
    }
    Graph(){fill(parent,parent+83,-1);}
    // Each edge must choose a distinct endpoint. A tree has one slot spare.
    // A unicyclic component uses them all. A second cycle is impossible.
    bool add(int a,int b){
        a=head(a); b=head(b);
        if(a==b){
            if(used[a]) return false;
            used[a]=true;
        }else{
            if(used[a] && used[b]) return false;
            parent[a]=b;
            used[b]|=used[a];
        }
        return true;
    }
};
struct Test {
    vector<Tape> tapes;
    Options after[32][32];
    int prev[32],x[32],alt[32];
    const Byte *wire;
    Test(const Byte *deck,const Byte *w,int before):wire(w){
        for(int b=0;b<83;b++) for(int d=1;d<83;d++){
            Tape tape;
            tape.slot=b;
            int k=b;
            for(auto& c:tape.card){c=deck[k]; k+=d; if(k>=83) k-=83;}
            tapes.push_back(tape);
        }
        for(int i=0;i<32;i++){
            prev[i]=i?w[i-1]:before;
            assert(w[i]!=prev[i]);
            x[i]=find(deck,deck+83,w[i])-deck;
            alt[i]=prev[i]<0?x[i]:int(find(deck,deck+83,prev[i])-deck);
        }
        for(int i=0;i<32;i++) for(auto& tape:tapes){
            int h=0;
            if(tape.deal(h,prev[i])!=w[i]) continue;
            for(int j=i+1;j<32;j++){
                int k=h;
                if(tape.deal(k,prev[j])!=w[j]) continue;
                auto& v=after[i][j];
                assert(v.count<4);
                v.list[v.count++]={&tape,k};
            }
        }
    }
    int classify(const Byte* text) const {
        int first[32], count=0;
        unsigned fresh=0,twice=0;
        bool overlap=false;
        __uint128_t slots=0;
        int other[32],letters[32];
        Options paths[32];
        for(int j=0;j<32;j++){
            int a=text[j];
            unsigned flag=1u<<a;
            bool need=false;
            if(!(fresh&flag)){
                first[a]=j;
                letters[count++]=a;
                fresh|=flag;
                other[a]=alt[j];
                __uint128_t bit=__uint128_t(1)<<x[j];
                if(slots&bit) overlap=true;
                need=true;  // a unique new slot can still be an earlier fallback
                slots|=bit;
            }else{
                int i=first[a];
                if(twice&flag) paths[a].advance(prev[j],wire[j]);
                else{
                    paths[a]=after[i][j];
                    twice|=flag;
                }
                if(!paths[a].count) return j;
                if(other[a]!=x[i] && !paths[a].alternate(x[i])){
                    other[a]=x[i]; need=true;
                }
            }
            if(need && overlap){
                Graph g;
                for(int k=0;k<count;k++){
                    int u=letters[k];
                    if(!g.add(x[first[u]],other[u])) return 32+j;
                }
            }
        }
        return 64;
    }
};
extern "C" void audit(const Byte *deck,const Byte *w,int prev,const Byte *book,int offsets,int64_t *hist) {
    Test test(deck,w,prev);
    for(int i=0;i<offsets;i++) hist[test.classify(book+i)]++;
}
