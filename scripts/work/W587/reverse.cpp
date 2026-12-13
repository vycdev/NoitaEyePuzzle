// Independent decision: from the last visible sign towards the first.
// Recompute the flag-pair packing by DP on small connected components.
#include <cstdint>
#include <cassert>
#include <algorithm>
#include <vector>
#include <cstring>
using std::min;
using std::max;
struct Reverse {
    int n,mode,target;
    int x[160],last[83],prev[160],count[83],D=0;
    bool adj[83][83]={},wild;
    int start;
    bool postMode=false;
    bool allowed[83][83]={};
    std::vector<int> groups[83];
    int group[83],inGroup[83],active[83],baseTotal=0;
    std::vector<int> table[83];
    int code[83],owner[160],terminal,tail;
    uint64_t nodes=0;
    bool better=false;
    void gather(int v,int id){
        group[v]=id;
        inGroup[v]=1<<groups[id].size();
        groups[id].push_back(v);
        for(int w=0;w<83;++w)if(adj[v][w] && group[w]<0)gather(w,id);
    }
    void prepare(const unsigned char *y,bool post){
        start=y[0];postMode=post;
        std::fill_n(last,83,-1);
        std::fill_n(group,83,-1);
        for(int i=0;i<n;++i){
            int v=x[i]=y[post?n-1-i:i];
            prev[i]=last[v];last[v]=i;
            count[v]++;
        }
        wild=count[start]==1;
        for(int a=0;a<83;++a)if(count[a]){
            ++D;
            for(int b=0;b<83;++b)if(b!=a && count[b] && !(wild && b==start)){
                bool ok=true;
                for(int i=1;i<n;++i)if(y[i]==b && y[i-1]!=a)ok=false;
                if(ok){adj[a][b]=adj[b][a]=true;if(b!=start)allowed[a][b]=allowed[b][a]=true;}
            }
        }
        for(int v=0;v<83;v++)if(count[v] && group[v]<0){
            gather(v,v);
            assert(groups[v].size()<=20);
            int full=active[v]=(1<<groups[v].size())-1;
            table[v].resize(full+1);
            for(int s=1;s<=full;++s){
                int a=groups[v][__builtin_ctz(s)];
                int r=s^inGroup[a];
                int best=table[v][r];
                for(int b:groups[v])if((r&inGroup[b]) && adj[a][b])
                    best=max(best,1+table[v][r^inGroup[b]]);
                table[v][s]=best;
            }
            baseTotal+=table[v][full];
        }
    }
    bool present(int v) const{return active[group[v]]&inGroup[v];}
    int toggle(int v){
        int g=group[v],old=table[g][active[g]];
        active[g]^=inGroup[v];
        return table[g][active[g]]-old;
    }
    int bestPairs(int left,int pairs) const{
        if(!wild || !present(start))return pairs;
        int g=group[start],s=active[g];
        int smaller=pairs-table[g][s]+table[g][s^inGroup[start]];
        return max(pairs,smaller+(left-1>2*smaller));
    }
    int withoutHidden(){
        int g=group[start],full=active[g];
        if(!present(start))return table[g][full];
        int rest=full^inGroup[start];
        int best=table[g][rest];
        for(int v:groups[g])if((rest&inGroup[v]) && allowed[start][v])
            best=max(best,1+table[g][rest^inGroup[v]]);
        return best;
    }
    void visit(int p,int left,int pairs,int forced){
        if(++nodes>300000000 || better)return;
        // Optimistically allow a hidden first predecessor until the last
        // length is fixed. At a complete path check room explicitly.
        int bound=left-bestPairs(left,pairs);
        if(mode==1 && D-left>5)return;
        if(forced<0 && bound<target){
            bool closed=postMode && mode==0 && tail && code[terminal]==tail;
            if(!closed || left-pairs+table[group[start]][active[group[start]]]-withoutHidden()<target){
                better=true;return;
            }
        }
        int need=max(0,bound-target+1);
        if(mode==1 && need>5-(D-left))return;
        int cost=0,largest=0;
        for(int gap=1;need>0 && cost<=p;++gap){
            if(!owner[gap]){
                cost+=gap+1;largest=gap+1;--need;
            }
        }
        if(cost>p)return;
        int limit=max(forced,cost-largest);
        for(int q=p-2;q>=limit;--q){
            int v=x[q];
            bool fresh=present(v);
            if(fresh && q!=last[v])continue;
            int k=p-q-1;
            int z=mode==1?1+(k-1)%5:k;
            if(owner[z] && owner[z]!=v+1)continue;
            if(mode!=2 && code[v] && code[v]!=z)continue;
            if(mode==0 && v==terminal && k<tail)continue;
            int before=owner[z],old=code[v];
            owner[z]=v+1;code[v]=z;
            int must;
            if(fresh)must=max(forced,prev[q]);
            else {
                must=q-1;
                while(must>=0 && present(x[must]))--must;
            }
            int delta=fresh?toggle(v):0;
            visit(q,left-fresh,pairs+delta,must);
            if(fresh)toggle(v);
            owner[z]=before;code[v]=old;
            if(nodes>300000000 || better)return;
        }
    }
    void search(){
        if(D-bestPairs(D,baseTotal)<target){better=true;return;}
        for(int p=n-1;p>=0;--p)if(last[x[p]]==p){
            terminal=x[p];tail=n-p-1;
            int delta=toggle(x[p]);
            visit(p,D-1,baseTotal+delta,prev[p]);
            toggle(x[p]);
            if(nodes>300000000 || better)return;
        }
    }
};
extern "C" uint64_t reverse_bound(const unsigned char *y,int n,int mode,int post,int target){
    Reverse r{};
    r.n=n;r.mode=mode;r.target=target;
    r.prepare(y,post);r.search();
    return r.better?0:r.nodes;
}
