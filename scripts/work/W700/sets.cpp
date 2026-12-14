#include "fast.hpp"
// Conservative hold-last timing with arbitrary advances. Only future glyphs
// need tracking. Coalesce consecutive times when their coordinate sets agree.
using Bits = __uint128_t;
Bits bit(int i){return Bits(1)<<i;}
struct Domains {
    Bits a[83]{};
    bool operator==(const Domains& d)const{return equal(a,a+83,d.a);}
};
struct Run {int lo,hi;Domains p;};
using Runs=vector<Run>;
void append(Runs& out,int l,int h,const Domains& p){
    if(!out.empty() && out.back().hi==l && out.back().p==p) out.back().hi=h;
    else out.push_back({l,h,p});
}
struct Timetable {
    vector<Bits> good;
    vector<int> zero,boundaries;
    Timetable(const vector<pair<int,int>>& seq,int events,int A,int size,bool verify){
        Perm d=identity();
        for(int t=0;t<=int(seq.size())*(events-1);t++){
            int z=0;
            Bits mask=0;
            if(!verify){
                z=d[0];
                for(int i=1;i<=A;i++) mask|=bit(d[i]);
            }else{
                for(int i=0;i<size;i++){
                    if(!d[i]) z=i;
                    if(d[i]>0 && d[i]<=A) mask+=bit(i);
                }
            }
            if(t && zero.back()!=z) boundaries.push_back(t);
            good.push_back(mask);zero.push_back(z);
            auto [i,j]=seq[t%seq.size()];
            if(!verify) swap(d[i],d[j]);
            else for(int k=0;k<size;k++) d[k]=(d[k]==i?j:d[k]==j?i:d[k]);
        }
    }
};

// If the demanded glyph has a single possible coordinate, remove that
// coordinate from every other glyph. Other all-different constraints are
// intentionally relaxed.
bool filter(Domains& p,int g,Bits mask,int size,bool verify){
    Bits demand=p.a[g]&mask;
    if(!demand) return false;
    p.a[g]=demand;
    if(!verify){
        if(!(demand&(demand-1))){
            for(int i=0;i<size;i++) if(i!=g){
                p.a[i]&=~demand;
                if(!p.a[i]) return false;
            }
        }
    }else if(__builtin_popcountll(uint64_t(demand))+__builtin_popcountll(uint64_t(demand>>64))==1){
        for(int i=size-1;i>=0;i--) if(i!=g){
            if(p.a[i]==demand) return false;
            if(p.a[i]&demand) p.a[i]^=demand;
        }
    }
    return true;
}

void emit(Domains& p,int g,int z,int size,bool verify){
    Bits old=p.a[g],b=bit(z);
    if(!verify){
        for(int i=0;i<size;i++) if(p.a[i]&b) p.a[i]=(p.a[i]|old)&~b;
        p.a[g]=b;
    }else{
        // If a non-output could have occupied z, union all allowed
        // destination coordinates. No other glyph may end at z.
        for(int i=size-1;i>=0;i--){
            if(i==g) p.a[i]=b;
            else if((p.a[i]>>z)&1) p.a[i]=(p.a[i]^b)|(old&~b);
        }
    }
}

struct Result {int fail;int total;int maxruns;};
Result solve(const Timetable& tt,Perm deck,const Wire& w,int size,int L,bool verify){
    Domains init;
    for(int i=0;i<size;i++) init.a[deck[i]]=bit(i);
    Runs pre{{0,1,init}},valid;
    int peak=1;
    for(int k=0;k<int(w.size());k++){
        int g=w[k];
        valid.clear();
        for(auto& run:pre){
            for(int l=run.lo,end;l<run.hi;l=end){
                Bits demand=run.p.a[g]&tt.good[l];
                end=l+1;
                while(end<run.hi && (run.p.a[g]&tt.good[end])==demand) end++;
                if(!demand) continue;
                auto p=run.p;
                if(filter(p,g,tt.good[l],size,verify)) append(valid,l,end,p);
            }
        }
        if(valid.empty()) return {k,0,peak};
        peak=max(peak,int(valid.size()));
        if(k+1==int(w.size())) break;
        pre.clear();
        if(!verify){
            // Iterate changes to the head and tail of the active queue.
            size_t i=0,j=0;
            int u=valid.front().lo;
            auto next=lower_bound(tt.boundaries.begin(),tt.boundaries.end(),u);
            while(i<valid.size()){
                if(u<valid[i].lo) u=valid[i].lo;
                while(j<valid.size() && valid[j].lo<=u) ++j;
                while(next!=tt.boundaries.end() && *next<=u) ++next;
                assert(j>i);
                int end=valid[i].hi+L;
                if(j<valid.size()) end=min(end,valid[j].lo);
                if(next!=tt.boundaries.end()) end=min(end,*next);
                Domains p=valid[i].p;
                for(size_t h=i+1;h<j;h++){
                    for(int x=0;x<size;x++) p.a[x]|=valid[h].p.a[x];
                }
                emit(p,g,tt.zero[u],size,false);
                append(pre,u,end,p);
                u=end;
                if(u==valid[i].hi+L) ++i;
            }
        }else{
            // Replay by scattering whole expanded intervals over an explicit
            // partition. Its endpoints are independent of the queue scan.
            vector<int> cuts;
            for(auto& r:valid){cuts.push_back(r.lo);cuts.push_back(r.hi+L);}
            for(int t=valid.front().lo+1;t<valid.back().hi+L;t++)
                if(tt.zero[t]!=tt.zero[t-1]) cuts.push_back(t);
            sort(cuts.begin(),cuts.end());
            cuts.erase(unique(cuts.begin(),cuts.end()),cuts.end());
            vector<Domains> pool(cuts.size()-1);
            size_t j=0;
            for(auto& r:valid){
                while(cuts[j]<r.lo) j++;
                for(size_t i=j;cuts[i]<r.hi+L;i++)
                    for(int x=0;x<size;x++) pool[i].a[x]|=r.p.a[x];
            }
            for(size_t i=0;i<pool.size();i++) if(pool[i].a[g]){
                emit(pool[i],g,tt.zero[cuts[i]],size,true);
                append(pre,cuts[i],cuts[i+1],pool[i]);
            }
        }
    }
    int total=0;
    for(auto& r:valid) total+=r.hi-r.lo;
    return {-1,total,peak};
}
int main(int argc,char** argv){
    assert(argc==2);
    bool verify=stoi(argv[1]);
    Record rec;
    auto start=chrono::steady_clock::now();
    int ncase;
    cin>>ncase;
    for(int i=0;i<ncase;i++){
        int size,first,A,L,n,q;
        cin>>size>>first>>A>>L>>n>>q;
        assert(!first);
        vector<pair<int,int>> pairs(q);
        for(auto& ab:pairs) cin>>ab.first>>ab.second;
        Perm d=identity();
        for(int j=0;j<size;j++){int c;cin>>c;d[j]=c;}
        Wire line(n);
        for(int& v:line) cin>>v;
        Timetable cal(pairs,n,A,size,verify);
        auto r=solve(cal,d,line,size,L,verify);
        cout<<"control "<<i<<' '<<r.fail<<' '<<r.total<<' '<<r.maxruns<<"\n";
    }
    cout<<"controls "<<ncase<<endl;
    int cases;
    cin>>cases;
    for(int no=0;no<cases;no++){
        if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>=600) break;
        int dir,origin,m,h,A;
        cin>>dir>>origin>>m>>h>>A;
        assert(cin);
        vector<pair<int,int>> pairs;
        for(int t=origin,i=0;i<82;i++,t=(t+dir+82)%82) pairs.emplace_back(82-t,rec.j[t]);
        Perm d=rec.deck;
        if(h) swap(d[0],*find(d.v,d.v+83,rec.lines[m][2]));
        Wire line(rec.lines[m].begin()+3,rec.lines[m].end());
        Timetable tt(pairs,line.size(),A,83,verify);
        auto r=solve(tt,d,line,83,82,verify);
        cout<<"case "<<no<<' '<<(r.fail<0?-1:r.fail+3)<<' '<<r.total<<' '<<r.maxruns<<"\n";
        if(no%250==249) cerr<<no+1<<"/"<<cases<<" complete"<<endl;
    }
    cout<<"elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
