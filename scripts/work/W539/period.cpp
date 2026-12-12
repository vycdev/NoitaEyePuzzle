// Read panel lengths and canonical labels from stdin. Bit 1 means front.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using Wide = unsigned __int128;
using Packet = vector<vector<int>>;
int count_bits(Wide v) {
    return __builtin_popcountll(v)+__builtin_popcountll(v>>64);
}

int reader(int r) {
#ifdef FOLDED
    return min(r,82-r);
#else
    return r;
#endif
}

using Candidates = vector<pair<unsigned,Wide>>;
struct Constraint {
    unsigned previous;
    int width;
    vector<unsigned> layers;
    int left(unsigned w) const {
        int f=0;
        for(auto mask:layers) f+=__builtin_popcount(mask&w);
        return f;
    }
};

struct Problem {
    vector<Constraint> first,again;
    Problem(const Packet &x,int p) {
        for(auto &row:x) {
            map<int,int> last;
            for(int t=0;t<(int)row.size();++t) {
                int g=row[t],a=last.count(g)?last[g]:-1;
                Constraint c{a<0?0u:1u<<(a%p),82,{}};
                // Each additional copy of a residue occupies another layer.
                for(auto [card,j]:last) if(j>a) {
                    unsigned bit=1u<<(j%p);
                    size_t l=0;
                    while(l<c.layers.size() && (c.layers[l]&bit)) ++l;
                    if(l==c.layers.size()) c.layers.push_back(0);
                    c.layers[l]|=bit;
                    --c.width;
                }
                (a<0?first:again).push_back(c);
                last[g]=t;
            }
        }
    }

    // Only need uncovered intervals. Bucket their starts by right endpoint.
    int cover(unsigned w,Wide sites) const {
        int start[83]={};
        for(auto &c:first) {
            int l=c.left(w),r=l+c.width;
#ifdef FOLDED
            int a=min(reader(l),reader(r)),b=(l<=41 && r>=41)?41:max(reader(l),reader(r));
            l=a;
            r=b;
#endif
            if(!((sites>>l)&((Wide(2)<<(r-l))-1))) start[r]=max(start[r],l+1);
        }
        int prev=0,total=count_bits(sites);
        for(int i=0;i<83;i++) if(start[i]>prev) {
            prev=i+1;
            total++;
        }
        return total;
    }
    array<int,4> minimize(int p,Candidates *out=nullptr) const {
        int b=84,d=84,u=-1,v=-1;
        for(unsigned w=1;w<(1u<<p);w+=2) {
            Wide mask=0;
            for(auto &c:again) {
                int r=c.left(w)+((w&c.previous)?0:c.width);
                mask|=Wide(1)<<reader(r);
            }
            int k=count_bits(mask);
            if(k<b) b=k,u=w;
            if(out && k<=30) out->emplace_back(w,mask);
#ifdef FOLDED
            if(k<d || k<=30) {
#else
            if(k<d) {
#endif
                int h=cover(w,mask);
                if(h<d) d=h,v=w;
            }
        }
        return {b,u,d,v};
    }
};

// Independent enumeration. Visit complement representatives with initial B.
// Build rank changes directly by scanning the open gap backwards, and
// maintain occupancy counts under single-bit Gray transitions.
array<int,2> gray(const Packet &x,int p,Candidates *out=nullptr) {
    vector<vector<pair<int,int>>> edits(p);
    vector<int> ranks;
    array<int,83> freq{};
    for(auto &row:x) for(int t=0;t<(int)row.size();t++) {
        int j=t-1;
        array<bool,125> seen{};
        vector<int> delta(p);
        int r=82;
        for(;j>=0 && row[j]!=row[t];--j) if(!seen[row[j]]) {
            seen[row[j]]=true;
            ++delta[j%p];
            --r;
        }
        if(j<0) continue;
        delta[j%p]-=r;
        for(int i=1;i<p;++i) if(delta[i]) edits[i].emplace_back(ranks.size(),delta[i]);
        ++freq[reader(r)];
        ranks.push_back(r);
    }
    int used=83-count(freq.begin(),freq.end(),0),best=used;
    unsigned word=0,win=0;
    auto emit=[&]() {
        if(!out || used>30) return;
        Wide flipped=0;
        for(int r:ranks) flipped|=Wide(1)<<reader(82-r);
        out->emplace_back(((1u<<p)-1)^word,flipped);
    };
    emit();
    for(unsigned i=1;i<(1u<<(p-1));++i) {
        int bit=1+__builtin_ctz(i);
        word^=1u<<bit;
        int sign=word&(1u<<bit)?1:-1;
        for(auto [k,d]:edits[bit]) {
            int &r=ranks[k];
            used-=--freq[reader(r)]==0;
            r+=sign*d;
            used+=freq[reader(r)]++==0;
        }
        emit();
        if(used<best) best=used,win=word;
    }
    return {best,(int)win};
}

int main() {
    int m,limit,private_mode;
    while(cin>>m>>limit>>private_mode) {
        Packet x(m);
        for(auto &row:x) {
            int n; cin>>n;
            row.resize(n);
            for(int &g:row) cin>>g;
        }
        if(private_mode==4) {
#ifdef FOLDED
            for(int p=1;p<=limit;++p) {
                Candidates a,b;
                Problem problem(x,p);
                problem.minimize(p,&a);
                gray(x,p,&b);
                sort(b.begin(),b.end());
                assert(a==b);
                for(auto [w,s]:a) {
                    cout<<p<<" "<<w<<" "<<(unsigned long long)s<<" "<<problem.cover(w,s)<<"\n";
                }
            }
#else
            return 1;
#endif
            continue;
        }
        if(private_mode==3) {
            assert(m==2);
            array<vector<Wide>,2> banks;
            for(int i=0;i<2;i++) for(int p=1;p<=limit;p++) {
                Packet y{x[i]};
                Candidates a,b;
                Problem(y,p).minimize(p,&a);
                gray(y,p,&b);
                sort(b.begin(),b.end());
                assert(a==b);
                for(auto [w,s]:a) {
                    cout<<i<<" "<<p<<" "<<w<<" "<<(unsigned long long)s<<" "<<(unsigned)(s>>64)<<"\n";
                    banks[i].push_back(s);
                    if(i==1) {
                        Wide r=0;
                        for(int j=0;j<83;++j) if(s>>j&1) r|=Wide(1)<<(82-j);
                        banks[i].push_back(r);
                    }
                }
            }
            unsigned long long hits=0;
            for(Wide a:banks[0]) for(Wide b:banks[1]) hits+=count_bits(a|b)<=30;
            cout<<-1<<" "<<hits<<endl;
            continue;
        }
        int first=private_mode==2?25:1;
        vector<int> running(m,84);
        for(int p=first;p<=limit;++p) {
            for(int i=0;i<(private_mode?m:1);++i) {
                Packet y=private_mode?Packet{x[i]}:x;
                auto a=Problem(y,p).minimize(p);
                auto b=gray(y,p);
                assert(a[0]==b[0]);
                running[i]=min(running[i],a[2]);
                cout<<p<<" "<<i;
                for(int v:a) cout<<" "<<v;
                cout<<" "<<b[1]<<endl;
            }
            if(private_mode && *max_element(running.begin(),running.end())<=27) break;
        }
    }
}
