// Simultaneous traversal of two reversed multigraphs with fixed endpoints.
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
using namespace std;
using Word = vector<int>;
constexpr int K=83;
struct Graph {
    int first, last, n;
    int count[K][K]{};
    Word adj[K];
    bool exact[40][K]{};
    void read() {
        cin>>n;
        int a,b;
        cin>>first;
        a=first;
        for(int i=1;i<n;i++){
            cin>>b;
            if(count[b][a]++==0) adj[b].push_back(a);
            a=b;
        }
        last=a;
        exact[0][first]=true;
        for(int t=1;t<40;t++) for(int u=0;u<K;u++)
            for(int v:adj[u]) exact[t][u]|=exact[t-1][v];
    }
    // Return a forward path by popping exhausted vertices of the reverse trail.
    Word fill(int from,int to,int need) const {
        Word rem[K];
        for(int i=0;i<K;i++) for(int v:adj[i])
            rem[i].insert(rem[i].end(),count[i][v],v);
        Word stack{from},out;
        while(!stack.empty()){
            int u=stack.back();
            if(rem[u].empty()){
                out.push_back(u);
                stack.pop_back();
            }else{
                stack.push_back(rem[u].back());
                rem[u].pop_back();
            }
        }
        if(int(out.size())!=need || out.front()!=to || out.back()!=from) return {};
        return out;
    }
};
struct Search {
    Graph x,y;
    int lo,hi,h,offset=-1,width=-1;
    long long cap,nodes=0;
    int f[K],g[K],a[40],b[40],latest[K];
    Word donor,head;
    bool possible[40][K]{};
    bool finish(int w,int s,int left){
        int u=b[w+s-left-1];
        if(!y.exact[left][u]) return false;
        if(left){
            for(int v:y.adj[u]) if(y.count[u][v]){
                y.count[u][v]--;
                b[w+s-left]=v;
                if(finish(w,s,left-1)) return true;
                y.count[u][v]++;
            }
            return false;
        }
        auto tail=y.fill(y.last,b[0],y.n-w-s+1);
        if(tail.empty()) return false;
        auto pre=x.fill(a[w-1],x.first,x.n-w+1);
        if(pre.empty()) return false;
        donor=pre;
        for(int k=w-2;k>=0;k--) donor.push_back(a[k]);
        for(int k=w+s-1;k>=1;k--) head.push_back(b[k]);
        head.insert(head.end(),tail.begin(),tail.end());
        offset=s;
        width=w;
        return true;
    }
    bool visit(int u,int v,int w,int repeats){
        if(nodes>=cap) return false;
        nodes++;
        if(!possible[w][v]) return false;
        int old=latest[u];
        if(old>=0){
            if(f[u]!=v) return false;
            repeats++;
        }else{
            if(g[v]>=0) return false;
            f[u]=v;
            g[v]=u;
        }
        a[w-1]=u;
        b[w-1]=v;
        latest[u]=w-1;
        if(w>=lo && repeats>=h && (y.exact[0][v] || y.exact[2][v])){
            int cut=w-w/2,hits=0;
            for(int k=0;k<cut;k++) hits+=latest[a[k]]>=cut;
            if(hits>=h && (finish(w,0,0)||finish(w,2,2))) return true;
        }
        if(w<hi && repeats+hi-w>=h && nodes<cap){
            for(int p:x.adj[u]) if(x.count[u][p]){
                x.count[u][p]--;
                for(int q:y.adj[v]) if(y.count[v][q]){
                    y.count[v][q]--;
                    if(visit(p,q,w+1,repeats)) return true;
                    y.count[v][q]++;
                }
                x.count[u][p]++;
            }
        }
        latest[u]=old;
        if(old<0) f[u]=g[v]=-1;
        return false;
    }
    void run(){
        x.read();y.read();
        fill_n(latest,K,-1);fill_n(f,K,-1);fill_n(g,K,-1);
        for(int w=1;w<=hi;w++) for(int v=0;v<K;v++)
            for(int t=max(w,lo);t<=hi;t++)
                possible[w][v]|=y.exact[t-w][v] || y.exact[t-w+2][v];
        for(int v=0;v<K && nodes<cap;v++)
            if(visit(x.last,v,1,0)) break;
        cout<<(width>=0?"YES":nodes>=cap?"UNKNOWN":"NO")<<" "<<nodes<<" "<<width<<" "<<offset;
        for(int v:donor) cout<<" "<<v;
        for(int v:head) cout<<" "<<v;
        cout<<endl;
    }
};
int main(){
    for(;;){
        Search s;
        if(!(cin>>s.lo>>s.hi>>s.h>>s.cap)) return 0;
        s.run();
    }
}
