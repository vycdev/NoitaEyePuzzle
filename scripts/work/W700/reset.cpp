#include "fast.hpp"
#include <cstring>
#include <unordered_set>

// Exact projected feasibility for a restarting tape. Store no parents.
struct Projected {
    Byte at[16]{};
    bool operator==(const Projected& p) const{return !memcmp(at,p.at,16);}
};
struct Hash {
    size_t operator()(const Projected& p)const{
        uint64_t a,b;
        memcpy(&a,p.at,8);memcpy(&b,p.at+8,8);
        return (a*0x9e3779b97f4a7c15ULL)^(b*0xc2b2ae3d27d4eb4fULL);
    }
};
using Layer=unordered_set<Projected,Hash>;
struct Outcome {int status;int expanded;int peak;};
// status 1 = terminal prefix, 0 = empty, -1 = cap
struct Model {
    int size,L;
    bool first;
    vector<Perm> raw,physical;
    vector<pair<int,int>> pairs;
    int dist[83]{};
    Model(int n,const vector<pair<int,int>>& seq,bool before):size(n),L(seq.size()),first(before),pairs(seq){
        // Physical gather and direct evolution of each initial slot, independent.
        Perm d=identity(),pos=identity();
        for(int i=0;i<=L;i++){
            raw.push_back(pos);
            physical.push_back(d);
            for(int j=0;j<size;j++) assert(d[pos[j]]==j);
            if(i==L) break;
            auto [a,b]=seq[i];
            if(first && (!a || !b)) continue;
            swap(d[a],d[b]);
            for(int k=0;k<size;k++) pos[k]=pos[k]==a?b:pos[k]==b?a:pos[k];
        }
    }
    void prepare(int A){
        // Unheld trajectory until first demand. Reaching zero earlier counts
        // as a free escape, so a failed distance test is conclusive.
        for(int i=0;i<size;i++) dist[i]=i<=A?0:100;
        for(int j=1;j<=16;j++){
            for(int i=A+1;i<size;i++) if(dist[i]>j)
                for(auto& q:raw) if(dist[q[i]]<j){dist[i]=j;break;}
        }
        // Verify distances by growing the permitted predecessors in parallel.
        array<bool,83> ok{};
        for(int i=0;i<=A;i++) ok[i]=true;
        for(int k=0;k<=16;k++){
            auto old=ok;
            for(int i=0;i<size;i++){
                assert(old[i]==(dist[i]<=k));
                if(old[i]) for(auto& d:physical) ok[d[i]]=true;
            }
        }
    }
    Outcome test(const Perm& d,const Wire& w,int A,int cap){
        prepare(A);
        Projected root;
        int n=w.size();
        assert(n<=16);
        auto p=inverse(d);
        for(int k=0;k<n;k++) root.at[k]=p[w[k]];
        Layer states{root},next;
        int expanded=0,peak=1;
        for(int k=0;k<n;k++){
            next.clear();
            for(auto& u:states){
                if(expanded==cap) return {-1,expanded,peak};
                expanded++;
                int r=u.at[k];
                if(!r || r>A) continue;
                if(k==n-1) return {1,expanded,peak};
                // Incremental images for all still needed slots. When neither
                // the held image nor any retained slot changed the state repeats.
                Projected v=u;
                if(first) for(int j=k;j<n;j++)
                    v.at[j]=v.at[j]==0?r:v.at[j]==r?0:v.at[j];
                for(int t=0;t<=L;t++){
                    if(t){
                        auto [a,b]=pairs[t-1];
                        if(a==b || (first && (!a || !b))) continue;
                        bool changed=false;
                        for(int j=k;j<n;j++){
                            if(v.at[j]==a){v.at[j]=b;changed=true;}
                            else if(v.at[j]==b){v.at[j]=a;changed=true;}
                        }
                        if(!changed) continue;
                    }
                    Projected post;
                    bool allowed=true;
                    for(int j=k+1;j<n;j++){
                        int x=v.at[j];
                        if(!first) x=x==0?v.at[k]:x==v.at[k]?0:x;
                        // Independent formula from old positions and endpoints.
                        int z=u.at[j], check;
                        if(first){
                            check=raw[t][z==r?0:z==0?r:z];
                        }else{
                            check=z==r?0:z==physical[t][0]?raw[t][r]:raw[t][z];
                        }
                        assert(x==check);
                        post.at[j]=x;
                        if(dist[x]>j-k-1) allowed=false;
                    }
                    if(!allowed || !post.at[k+1] || post.at[k+1]>A) continue;
                    if(k+2==n) return {1,expanded,peak};
                    next.insert(post);
                    if(int(next.size())>cap) return {-1,expanded,int(next.size())};
                }
            }
            if(next.empty()) return {0,expanded,peak};
            peak=max(peak,int(next.size()));
            states.swap(next);
        }
        return {0,expanded,peak};
    }
};
int main(){
    Record rec;
    auto start=chrono::steady_clock::now();
    int ncase;
    cin>>ncase;
    for(int i=0;i<ncase;i++){
        int n,first,A,L,q;
        cin>>n>>first>>A>>L>>q;
        vector<pair<int,int>> pairs(L);
        for(auto& ab:pairs) cin>>ab.first>>ab.second;
        Perm d=identity();
        for(int j=0;j<n;j++){int c;cin>>c;d[j]=c;}
        Wire line(q);
        for(int& v:line) cin>>v;
        auto r=Model(n,pairs,first).test(d,line,A,50000);
        cout<<"control "<<i<<' '<<r.status<<"\n";
    }
    cout<<"controls "<<ncase<<endl;
    int id=0;
    for(int dir:{1,-1}) for(int first:{0,1}) for(int t=0;t<82;t++){
        vector<pair<int,int>> pairs;
        for(int q=0;q<82;q++){
            int u=(t+q*dir+82)%82;
            pairs.emplace_back(82-u,rec.j[u]);
        }
        Model model(83,pairs,first);
        for(int m=3;m<9;m++) for(int h:{0,1}) for(int A:{27,30}){
            if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>=450) goto finish;
            auto& w=rec.lines[m];
            Perm d=rec.deck;
            if(h) swap(d[0],*find(d.v,d.v+83,w[2]));
            cout<<"case "<<id<<' '<<dir<<' '<<first<<' '<<t<<' '<<m<<' '<<h<<' '<<A;
            for(int len:{12,16}){
                Wire line(w.begin()+3,w.begin()+3+len);
                Outcome out=model.test(d,line,A,50000);
                cout<<' '<<out.status<<' '<<out.expanded<<' '<<out.peak;
                if(out.status!=1) break;
            }
            cout<<"\n";
            id++;
        }
        if(t%20==19) cerr<<id<<" cells"<<endl;
    }
finish:
    cout<<"elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
