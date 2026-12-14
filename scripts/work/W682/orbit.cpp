// B. Forward cycle. A match from i may continue at any j in (i, end[i]).
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <vector>
using namespace std;
using U = uint64_t;
using Word = vector<unsigned char>;
constexpr U P=2147483647;
constexpr int block=262144;

struct Bounds {
    vector<int> end;
    vector<int> positions[83];
    int maxgap=0;
    Bounds(const Word& v, int width, int roots):end(v.size()) {
        // Right front moves only forward. Count labels still in the interval.
        int counts[83]{}, next=0, unique=0;
        for(int i=0;i<int(v.size());++i) {
            if(i<roots) positions[v[i]].push_back(i);
            while(next<int(v.size()) && (unique<=width || counts[v[next]])) {
                if(++counts[v[next]]==1) ++unique;
                ++next;
            }
            end[i]=next-1;
            if(--counts[v[i]]==0) --unique;
            maxgap=max(maxgap,end[i]-i);
        }
    }
};

struct Stat {
    U starts=0, nodes=0;
    int depth=0, peak=0;
};
struct Work {
    vector<int> cur, out;
    void search(const Word& v, const Bounds& b, const Word& word,
                const int* low, const int* high, Stat& result) {
        if(high==low) return;
        cur.assign(low,high);
        int size=int(cur.size()), matched=1;
        for(int t=1;t<int(word.size());++t) {
            out.clear();
            int scanned=-1;
            for(int i:cur) {
                // end[i] is nondecreasing. Intersect the interval union
                // with positions of the next symbol, never double-counting.
                int j=max(scanned,i)+1;
                scanned=b.end[i];
                while(j<=scanned) {
                    auto p=(const unsigned char*)memchr(v.data()+j,word[t],scanned-j+1);
                    if(!p) break;
                    int at=int(p-v.data());
                    out.push_back(at);
                    j=at+1;
                }
            }
            if(out.empty()) break;
            size+=int(out.size());
            if(size>100000) {
                assert(high-low>1);
                const int* mid=low+(high-low)/2;
                search(v,b,word,low,mid,result);
                search(v,b,word,mid,high,result);
                return;
            }
            cur.swap(out);
            ++matched;
        }
        result.depth=max(result.depth,matched);
        result.nodes+=size;
        result.peak=max(result.peak,size);
        result.starts+=high-low;
    }
    void run(const Word& v, const Bounds& b, const Word& word, Stat& r) {
        const auto& starts=b.positions[word.front()];
        if(!starts.empty()) search(v,b,word,starts.data(),starts.data()+starts.size(),r);
    }
};
Word read(){
    int n; cin>>n;
    Word v(n);
    for(auto& c:v) { int x; cin>>x; assert(0<=x && x<83); c=x; }
    return v;
}
inline U step(U s){
    U u=s*16807;
    U x=(u>>31)+(u&P);
    return x>=P ? x-P : x;
}
int main(){
    ios::sync_with_stdio(false);
    int tests;
    cin>>tests;
    Work job;
    for(int t=0;t<tests;++t){
        int k,r; cin>>k>>r;
        auto v=read(),w=read();
        int expected; cin>>expected;
        Bounds b(v,k,r);
        Stat z;
        job.run(v,b,w,z);
        assert(z.depth==expected);
    }
    int mode,count,limit;
    if(!(cin>>mode>>count>>limit)) return 0;
    vector<Word> words(count);
    int length=2;
    for(auto& w:words) { w=read(); length=max(length,int(w.size())); }
    vector<Stat> results(count);
    U state=234899046;
    int maximum=0;
    U moments[2]{};
    for(U base=0;base<P-1;base+=block) {
        int n=int(min<U>(block,P-1-base));
        Word v(n+limit*(length-1)+1);
        U s=state;
        for(int i=0;i<int(v.size());++i) {
#ifdef FILTERED
            v[i]=(mode==0 ? 82*s : 81*s+P/2)/P;
#else
            v[i]=(mode==0 ? 83*s : 82*s+P/2)/P;
#endif
            if(i<n) {
                moments[0]+=v[i];
                moments[1]+=v[i]*v[i];
            }
            s=step(s);
            if(i+1==n) state=s;
        }
        Bounds b(v,41,n);
        maximum=max(maximum,b.maxgap);
        if(maximum>limit) return 7;
        for(int i=0;i<count;++i) job.run(v,b,words[i],results[i]);
        if(base%(block*1024ULL)==0)
            cerr<<"forward "<<mode<<" "<<base+n<<"/"<<P-1<<" gap "<<maximum<<endl;
    }
    assert(state==234899046);
    cout<<P-1<<' '<<maximum<<' '<<moments[0]<<' '<<moments[1]<<'\n';
    for(auto r:results)
        cout<<r.depth<<' '<<r.starts<<' '<<r.peak<<' '<<r.nodes<<'\n';
}
