// Follow-up 1: a front of K letters in arbitrary order, then sorted suffix.
// Forget all links between different uses of a front letter. This makes
// contradictions stronger in scope but witnesses local to this relaxation.
#include "common.h"
#include <numeric>
// Optional smaller allowance for the cumulative ordered-suffix ladder.
uint64_t leftBranches=5000000;
void forkSet(Input& d){
    if(d.branches>=leftBranches)throw Timeout{};
    d.branch();
}
struct Ascending {
    Input& d;
    int A,K;
    struct History {
        int up=-1,k=-1,rank=-1;
        Mask possible=0;
        int8_t x[31]{};
        vector<int> out;
    };
    vector<History> h;
    vector<vector<int>> paths;
    vector<Mask> work;
    Mask images[30]{}, found=0;
    Ascending(Input& input,int m):d(input),A(d.A),K(m){}
    bool init(){
        map<vector<int>,int> where;
        for(int p=0;p<int(d.Y.size());p++){
            vector<int> key;
            int up=-1;
            for(int t=0;t<int(d.Y[p].size());t++){
                int k=d.K[p][t],y=d.Y[p][t];
                auto [it,add]=where.emplace(key,h.size());
                int i=it->second;
                if(add){
                    h.emplace_back();
                    h[i].possible=bit(A+!t)-1;
                    h[i].k=k;
                    if(!t && d.first>=0)h[i].possible=bit(d.first);
                    if(t && k<A){
                        h[i].up=up;h[i].rank=key.back();
                        h[up].out.push_back(i);
                    }
                }
                assert(k==h[i].k);
                for(Mask f=h[i].possible;f;f&=f-1){
                    int a=t?(low(f)+k)%A:low(f);
                    if(d.D[a][y]<0)h[i].possible^=f&-f;
                }
                if(!h[i].possible)return false;
                up=i;key.push_back(y);
            }
        }
        for(int i=1;i<int(h.size());i++)if(h[i].up>=0){
            int p=h[i].up;
            for(Mask f=h[p].possible;f;f&=f-1){
                int a=p?(low(f)+h[p].k)%A:low(f);
                h[i].x[low(f)]=d.D[a][h[i].rank];
            }
            if(countbits(h[p].possible)<=4 || h[p].up<0 || h[p].out.size()>1){
                vector<int> path{i};
                int q=i;
                while(h[q].out.size()==1 && path.size()<16){
                    q=h[q].out[0];path.push_back(q);
                }
                paths.push_back(path);
            }
        }
        auto score=[&](auto& p){
            int n=countbits(h[h[p[0]].up].possible);
            return n*20-int(p.size());
        };
        stable_sort(paths.begin(),paths.end(),[&](auto& a,auto& b){return score(a)<score(b);});
        work.resize(h.size());
        return true;
    }
    bool possible(bool leaf){
        // Cheap necessary paths. Ignore sibling requirements only here.
        for(auto& path:paths){
            Mask live=h[h[path[0]].up].possible;
            for(int j:path){
                Mask dest=0;
                for(;live;live&=live-1)dest|=images[h[j].x[low(live)]];
                live=h[j].possible&dest;
                if(!live)return false;
            }
        }
        if(!leaf)return true;
        // Exact bottom-up intersection. Each outgoing edge must work at one row.
        for(int i=int(h.size())-1;i>=0;--i){
            Mask live=h[i].possible;
            for(int j:h[i].out)
                for(Mask f=live;f;f&=f-1)
                    if(!(images[h[j].x[low(f)]]&work[j]))live^=f&-f;
            if(!live)return false;
            work[i]=live;
        }
        return true;
    }
    bool step(int first,int remaining,Mask front){
        if((++d.nodes&255)==0)d.check();
        Mask prefix=bit(K)-1;
        // Letters before first are settled. Among later letters a retained
        // x has between 0 and remaining of the unplaced front letters after x.
        for(int x=first;x<A;x++){
            int lo=max(first+remaining,x);
            int hi=min(A,x+remaining+1);
            images[x]=(remaining?prefix:0) | (hi>lo?bit(hi)-bit(lo):0);
        }
        if(!possible(!remaining))return false;
        if(!remaining){found=front;return true;}
        forkSet(d);
        for(int x=first;x<=A-remaining;x++){
            images[x]=prefix;
            if(step(x+1,remaining-1,front|bit(x)))return true;
            images[x]=bit(x+remaining);
        }
        return false;
    }
    bool solve(){return init() && step(0,K,0);}
};

struct Descending {
    Input& d;
    int A,K;
    struct Point {
        int parent=-1,offset=0,y=0;
        Mask rows=0;
        Mask pre[30]{};
        vector<int> children;
    };
    vector<Point> g;
    vector<int> roots,starts;
    Mask inverse[30]{},found=0;
    Descending(Input& input,int m):d(input),A(d.A),K(m){}
    bool init(){
        // Construct by pairwise common lengths and keep actual printing rows.
        vector<vector<int>> at(d.Y.size());
        for(int p=0;p<int(d.Y.size());++p){
            int share=-1,owner=-1;
            for(int j=0;j<p;++j){
                int t=0;
                while(t<int(d.Y[j].size()) && t<int(d.Y[p].size()) && d.Y[j][t]==d.Y[p][t])++t;
                t=min(t,int(d.Y[j].size())-1);
                if(t>share){share=t;owner=j;}
            }
            for(int t=0;t<int(d.Y[p].size());t++){
                int i=t<=share?at[owner][t]:int(g.size());
                at[p].push_back(i);
                if(i==int(g.size())){
                    g.emplace_back();
                    Point& v=g[i];
                    v.rows=bit(A+!t)-1;
                    if(!t && d.first>=0)v.rows=bit(d.first);
                    v.offset=d.K[p][t];
                    if(!t || v.offset==A)roots.push_back(i);
                    else{
                        v.parent=at[p][t-1];v.y=d.Y[p][t-1];
                        g[v.parent].children.push_back(i);
                    }
                }
                assert(g[i].offset==d.K[p][t]);
                for(Mask f=g[i].rows;f;f&=f-1)
                    if(d.D[low(f)][d.Y[p][t]]<0)g[i].rows^=f&-f;
                if(!g[i].rows)return false;
            }
        }
        for(int i=0;i<int(g.size());i++){
            auto& e=g[i];
            if(e.parent<0)continue;
            for(Mask f=g[e.parent].rows;f;f&=f-1)
                e.pre[d.D[low(f)][e.y]]|=f&-f;
            if(countbits(e.rows)<=5 || e.children.empty() || e.children.size()>1)
                starts.push_back(i);
        }
        stable_sort(starts.begin(),starts.end(),[&](int a,int b){
            return countbits(g[a].rows)<countbits(g[b].rows);
        });
        return true;
    }
    Mask before(int child,Mask live){
        Point& v=g[child];
        Mask xs=0,result=0;
        for(;live;live&=live-1)xs|=inverse[(low(live)+A-v.offset)%A];
        for(;xs;xs&=xs-1)result|=v.pre[low(xs)];
        return result;
    }
    Mask valid(int i){
        Mask a=g[i].rows;
        for(int child:g[i].children){
            a&=before(child,valid(child));
            if(!a)break;
        }
        return a;
    }
    bool step(int end,int left,Mask front){
        if((++d.nodes&255)==0)d.check();
        Mask uncertain=front|(left?bit(end)-1:0);
        for(int u=0;u<K;u++)inverse[u]=uncertain;
        // There are end-left retained letters below end. Their j-th (0-based)
        // is between j and j+left. Larger retained letters are fixed.
        for(int j=0;j<end-left;j++)inverse[j+K]=bit(j+left+1)-bit(j);
        if(left){
            // Short backward projections from narrow layers.
            for(int j:starts){
                if(countbits(g[j].rows)>5)break;
                Mask m=g[j].rows;
                for(int q=j;q>=0 && g[q].parent>=0;q=g[q].parent){
                    m=before(q,m);
                    if(!m)return false;
                }
            }
            // Check all complete trees with the current relaxed domains.
            for(int j:roots)if(!g[j].children.empty() && !valid(j))return false;
            forkSet(d);
            for(int x=end-1;x>=left-1;--x){
                if(step(x,left-1,front|bit(x)))return true;
                if(x>=left)inverse[K+x-left]=bit(x);
            }
            return false;
        }
        for(int j:roots)if(!valid(j))return false;
        found=front;return true;
    }
    bool solve(){return init() && step(A,K,0);}
};

template<class T> void runSuffix(int k){
    for(;;){
        Input d;
        if(!d.read())break;
        assert(k>=0 && k<=d.A);
        T t(d,k);
        string status;
        try{
            d.check();
            status=t.solve()?"YES":"NO";
            d.check();
        }catch(Timeout&){status="CAP";}
        cout<<d.tag<<" "<<status<<" "<<d.nodes<<" "<<d.branches<<" "<<(cpu()-d.begin)<<" "
            <<(status=="YES"?t.found:0)<<"\n";
    }
}
int main(int argc,char** argv){
    assert(argc==3 || argc==4);
    if(argc==4)leftBranches=stoull(argv[3]);
    ios::sync_with_stdio(false);cin.tie(nullptr);
    if(atoi(argv[1]))runSuffix<Descending>(atoi(argv[2]));
    else runSuffix<Ascending>(atoi(argv[2]));
}
