// I. Search a fixed directed tetragram inventory for a spelling with
// bounded longest common substring. Reverse mode changes search direction,
// tries exits in the opposite order, and uses substring lookup instead
// of a rolling index.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

using H=uint64_t;
struct Exit{int dest, count; char next;};
constexpr int G=26*26*26;
constexpr H radix=11400714819323198485ull;
struct Search {
    vector<Exit> adj[G];
    int pred[G],vertex[128],head[256],prev[128];
    H substrings[128],factor;
    bool reverse_mode;
    string x,path;
    int n,h,root;
    uint64_t nodes=0,total=0;
    bool over=false;

    bool forced() const{
        // A central edge can always be extended by every forced
        // incoming and outgoing step, except at the walk boundaries.
        int last=n-4,r[128]={},l=0;
        for(int i=last-1;i>=0;--i){
            int v=vertex[i+1];
            if(v!=root && adj[v].size()==1) r[i]=1+r[i+1];
        }
        for(int i=0;i<=last;++i){
            int u=vertex[i];
            l=(u!=vertex[0] && pred[u]>=0)?l+1:0;
            if(4+l+r[i]>=h) return true;
        }
        return false;
    }
    void prepare(){
        H hash=0;
        factor=1;
        for(int j=0;j<h;++j) factor*=radix;
        fill_n(head,256,-1);
        for(int j=0;j<n;++j){
            hash=hash*radix+x[j];
            if(j>=h) hash-=factor*x[j-h];
            if(j+1<h) continue;
            int k=hash>>56;
            prev[j]=head[k];head[k]=j;substrings[j]=hash;
        }
    }
    bool forbidden(H hash,int end) const{
        if(end+1<h) return false;
        const char *q=path.data()+end+1-h;
        if(reverse_mode) return x.find(q,0,h)!=string::npos;
        for(int p=head[hash>>56];p!=-1;p=prev[p])
            if(hash==substrings[p] && x.compare(p+1-h,h,q,h)==0) return true;
        return false;
    }
    bool visit(int t,int u,int differences,H hash){
        if(nodes>=250000){over=true;return false;}
        ++nodes;
        if(differences+n-t<n/4) return false;
        if(t==n){assert(u==root);return true;}
        for(auto &e:adj[u]) if(e.count){
            path[t]=e.next;
            H next=hash*radix+e.next;
            if(t>=h) next-=factor*path[t-h];
            if(forbidden(next,t)) continue;
            --e.count;
            bool ok=visit(t+1,e.dest,differences+(e.next!=x[t]),next);
            ++e.count;
            if(ok) return true;
            if(over) break;
        }
        return false;
    }
    char solve(string s){
        n=s.size();h=n/4+1;
        assert(n>=16 && n<=128 && n%4==0);
        if(reverse_mode) reverse(s.begin(),s.end());
        x=s;path=x;
        int idx=0;
        for(int i=0;i<n;++i){
            idx=idx%676*26+x[i]-'A';
            if(i>=2){
                vertex[i-2]=idx;
                adj[idx].clear();
                pred[idx]=-1;
            }
        }
        root=vertex[n-3];
        for(int i=0;i<=n-4;++i){
            int u=vertex[i],v=vertex[i+1];
            if(pred[v]==-1) pred[v]=u;
            else if(pred[v]!=u) pred[v]=-2;
            auto &a=adj[u];
            auto k=find_if(a.begin(),a.end(),[v](const Exit &e){return e.dest==v;});
            if(k==a.end()) a.insert(reverse_mode?a.begin():a.end(),Exit{v,1,x[i+3]});
            else ++k->count;
        }
        if(forced()) return 'B';
        nodes=0;over=false;
        prepare();
        H hash=(x[0]*radix+x[1])*radix+x[2];
        bool ok=visit(3,vertex[0],0,hash);
        total+=nodes;
        if(ok && reverse_mode) reverse(path.begin(),path.end());
        return ok?'Y':(over?'C':'N');
    }
};
static Search solver;
int main(int argc,char **argv){
    assert(argc==2);
    solver.reverse_mode=stoi(argv[1])!=0;
    string x;
    int n,r;
    while(cin>>n>>r>>x){
        string states;
        auto initial=solver.total;
        for(int s=0;s+n<=int(x.size());++s){
            if((s&127)==0 && double(clock())/CLOCKS_PER_SEC>=745.) break;
            char state=solver.solve(x.substr(s,n));
            if(state=='Y' && r>0) cout<<"w "<<n<<" "<<r<<" "<<s<<" "<<solver.path<<"\n";
            states.push_back(state);
        }
        bool incomplete=int(states.size())<int(x.size())-n+1;
        states.resize(x.size()-n+1,'?');
        cout<<"m "<<n<<" "<<r<<" "<<states<<" "<<solver.total-initial<<"\n";
        if(incomplete) break;
        if(r==50) cerr<<"n="<<n<<" CPU "<<double(clock())/CLOCKS_PER_SEC<<"\n";
    }
    cerr<<"native CPU "<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
