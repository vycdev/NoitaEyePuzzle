// B replay. Traverse from state 1 by the inverse multiplier.
// Build legal spans by recency order, then use a bit vector for each letter.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Long=uint64_t;
using Text=vector<int>;
constexpr Long prime=2147483647;
constexpr Long inverse=1407677000;
static_assert(inverse*16807%prime==1);
constexpr int stride=196608;

// Before inserting label x, the list consists of the first K+1 distinct
// labels in the suffix, nearest first. cut is where label K+2 first appears.
struct Recent {
    int pos[84], older[84], newer[84];
    int count=0, cut;
    Recent(int size):cut(size){
        fill(pos,pos+84,-1);
        older[83]=newer[83]=83;
    }
    int visit(int x,int i,int k){
        if(pos[x]!=-1){
            older[newer[x]]=older[x];
            newer[older[x]]=newer[x];
        } else if(count==k+1){
            int tail=newer[83];
            cut=pos[tail];
            pos[tail]=-1;
            newer[83]=newer[tail];
            older[newer[tail]]=83;
        } else ++count;
        pos[x]=i;
        newer[x]=83;
        older[x]=older[83];
        newer[older[x]]=x;
        older[83]=x;
        return cut;
    }
};

struct Totals {
    Long roots=0, count=0;
    int longest=0, peak=0;
};

struct Matching {
    vector<Long> mask[83];
    Text jump;
    Text a,b;
    int maxgap=0;
    void index(const Text& v,int k){
        for(auto& m:mask) m.assign((v.size()+63)/64,0);
        jump.resize(v.size());
        Recent recent(int(v.size()));
        for(int i=int(v.size())-1; i>=0; --i) {
            mask[v[i]][i>>6] |= Long(1)<<(i&63);
            jump[i]=recent.visit(v[i],i,k);
            maxgap=max(maxgap,jump[i]-i-1);
        }
    }
    // Append hits of [start,stop) using the raw label bitmap.
    static inline void get(const Long* m,int start,int stop,Text& found){
        if(start>=stop) return;
        int word=start>>6;
        int last=(stop-1)>>6;
        Long bits=m[word] & (~Long(0)<<(start&63));
        for(;;){
            if(word==last) bits &= ~Long(0)>>(63-((stop-1)&63));
            while(bits){
                found.push_back(64*word+__builtin_ctzll(bits));
                bits&=bits-1;
            }
            if(word==last) return;
            bits=m[++word];
        }
    }
    void test(const Text& pat,int lo,int hi,Totals& totals) {
        a.clear();
        get(mask[pat[0]].data(),lo,hi,a);
        int start=int(a.size()), cost=start;
        int d=0;
        while(!a.empty()){
            ++d;
            if(d==int(pat.size())) break;
            b.clear();
            const Long* dest=mask[pat[d]].data();
            for(int i:a){
                // Later equal endpoints replace all earlier ways to get there.
                int first=i+1;
                if(!b.empty()) first=max(first,b.back()+1);
                get(dest,first,jump[i],b);
            }
            cost+=int(b.size());
            if(cost>100000){
                int mid=(lo+hi)>>1;
                assert(mid>lo);
                test(pat,lo,mid,totals);
                test(pat,mid,hi,totals);
                return;
            }
            a.swap(b);
        }
        totals.roots+=start;
        totals.count+=cost;
        totals.longest=max(totals.longest,d);
        totals.peak=max(totals.peak,cost);
    }
};
Text load(){
    int n; cin>>n;
    Text v(n);
    for(auto& c:v) cin>>c;
    return v;
}
int main(){
    ios::sync_with_stdio(false);
    int q;
    cin>>q;
    Matching solver;
    while(q--){
        int k,r,n;
        cin>>k>>r;
        auto v=load(), pat=load();
        cin>>n;
        solver.index(v,k);
        Totals z;
        solver.test(pat,0,r,z);
        assert(z.longest==n);
    }
    int rounded,num,margin;
    if(!(cin>>rounded>>num>>margin)) return 0;
    vector<Text> patterns;
    vector<Totals> result(num);
    int length=2;
    for(int i=0;i<num;++i){
        patterns.push_back(load());
        length=max(length,int(patterns.back().size()));
    }
    solver.maxgap=0;
    Long state=1, sum=0,squares=0,done=0;
    Text v;
    while(done<prime-1){
        int n=min<Long>(stride,prime-1-done);
        v.resize(n+margin*length);
        Long s=state;
        for(int i=0;i<int(v.size());++i){
            // Distances from half-integers are >=1/(2p) for R and
            // from nonzero integer boundaries >=1/p for F.
            double u=double(s)/double(prime);
#ifdef FILTERED
            int raw=rounded ? int(81*u+0.5) : int(82*u);
#else
            int raw=rounded ? int(82*u+0.5) : int(83*u);
#endif
            v[i]=raw;
            if(i<n){ sum+=raw; squares+=raw*raw; }
            s=s*inverse%prime;
            if(i==n-1) state=s;
        }
        solver.index(v,41);
        if(solver.maxgap>margin) return 7;
        for(int j=0;j<num;++j) solver.test(patterns[j],0,n,result[j]);
        if(done%(stride*1024ULL)==0)
            cerr<<"backward "<<rounded<<" "<<done+n<<"/"<<prime-1<<" gap "<<solver.maxgap<<endl;
        done+=n;
    }
    assert(state==1);
    cout<<done<<" "<<solver.maxgap<<" "<<sum<<" "<<squares<<"\n";
    for(auto entry:result)
        cout<<entry.longest<<" "<<entry.roots<<" "<<entry.peak<<" "<<entry.count<<"\n";
}
