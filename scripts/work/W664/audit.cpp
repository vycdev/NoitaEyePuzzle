// Second 79-cell decision method. Select increasing occurrences of a rank,
// distribute them to positions in the two ordered source lists, then
// read backwards and test singleton gaps with Hall's condition.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
#include <unordered_map>
#include <unordered_set>
using namespace std;
using U=uint32_t;
using Bits=__uint128_t;
struct Flags {
    string s;
    unordered_set<U> seen[14][19][2],result;
    void enumerate(int i,int j,int last,U f) {
        if(!seen[i][j][last].insert(f).second) return;
        if(i+j==31) {result.insert(f);return;}
        for(int q=1;q>=0;--q) {
            if(q?j==18:i==13) continue;
            int k=q?13+j:i,h=last?12+j:i-1;
            bool next=(i+j && s[h]==s[k] && ((f>>h)&1)==0);
            enumerate(i+1-q,j+q,q,f|(U(next)<<k));
        }
    }
};
struct Model {
    U f;
    string s;
    int low[31],high[31],ng=0;
    U group[16];
    int8_t cache[14][19][2]{};
    bool marked(int k) const {return (f>>k)&1;}
    bool prior(int k,int h) const {
        return h<0 || marked(h)==(s[k]==s[h] && !marked(k));
    }
    // Place a fixed right neighbour h immediately after the prefix.
    bool prefix(int i,int j,int h) {
        if(i+j==0) return !marked(h);
        auto &r=cache[i][j][h>=13];
        if(r) return r==1;
        r=-1;
        for(int l=1;l>=0;--l) {
            if(l?j==0:i==0) continue;
            int x=l?12+j:i-1;
            if(prior(x,h) && prefix(i-1+l,j-l,x)) {
                low[x]=min(low[x],i+j-1);
                high[x]=max(high[x],i+j-1);
                r=1;
            }
        }
        return r==1;
    }
    void build(string text,U mask){
        s=text; f=mask;
        fill(low,low+31,31);fill(high,high+31,-1);
        assert(prefix(13,18,-1));
        for(int j=0;j<31;++j) {
            assert(low[j]<=high[j]);
            U equal=0;
            for(int i=0;i<31;++i) if(s[i]==s[j] && marked(i)==marked(j)) equal|=1u<<i;
            if(__builtin_ctz(equal)==j && (equal&(equal-1))) group[ng++]=equal;
        }
    }
};
struct Option {int rank;array<int,5> loc;};
struct Set {
    int k=0,fi=0,id[5];
    vector<Option> candidates;
    void sample(const vector<int> &pos,int start,int d,int *z,int r) {
        if(d<k) {
            for(int a=start;a<=int(pos.size())-k+d;++a) {
                z[d]=pos[a];
                sample(pos,a+1,d+1,z,r);
            }
            return;
        }
        if(z[k-1]-z[0]>78) return;
        for(int mask=0;mask<(1<<k);++mask) if(__builtin_popcount(mask)==fi) {
            int p=0,q=fi;
            Option o{r,{}};
            bool ok=true;
            for(int j=0;j<k;++j) {
                int h=(mask>>j&1)?p++:q++;
                o.loc[h]=z[j];
                if(h && h!=fi && z[j]-o.loc[h-1]<id[h]-id[h-1]) {ok=false;break;}
            }
            if(ok) candidates.push_back(o);
        }
    }
};
struct Panel {
    int n,w[160];
    vector<int> pos[83];
    unordered_map<U,Set> sets;
    void read() {
        cin>>n;
        for(int i=1;i<=n;++i) {cin>>w[i];pos[w[i]].push_back(i);}
    }
    Set *get(U g) {
        auto pr=sets.try_emplace(g);
        Set &c=pr.first->second;
        if(pr.second) {
            for(int i=0;i<31;++i) if(g>>i&1){
                c.id[c.k++]=i;
                c.fi+=i<13;
            }
            int q[5]{};
            for(int r=82;r>=0;--r) c.sample(pos[r],0,0,q,r);
        }
        return &c;
    }
};
struct Audit {
    const Model &m;
    Panel &v;
    Set *opts[16];
    int fixed[31]{},picked[31],size=0,order[31],timeline[31];
    Bits used=0;
    Audit(const Model &rule,Panel &panel):m(rule),v(panel){}
    bool hall(int begin) {
        int previous=-1,groups=0,need[16];Bits sets[16];
        for(int j=0;j<=31;++j) if(j==31 || timeline[j]) {
            if(j>previous+1) {
                int l=previous<0?begin:timeline[previous]+1;
                int u=j==31?begin+79:timeline[j];
                if(u-l<j-previous-1) return false;
                Bits choices=0;
                for(int p=l;p<u;++p) choices|=Bits(1)<<v.w[p];
                sets[groups]=choices&~used;
                need[groups++]=j-previous-1;
            }
            previous=j;
        }
        for(unsigned h=1;h<(1u<<groups);++h) {
            int d=0;Bits options=0;
            for(unsigned k=h;k;k&=k-1) {
                int r=__builtin_ctz(k);
                d+=need[r];options|=sets[r];
            }
            if(__builtin_popcountll(options)+__builtin_popcountll(options>>64)<d) return false;
        }
        return true;
    }
    bool walk(int i,int j,int h,int right,int rank,int lo,int hi) {
        int p=i+j;
        if(!p) {
            if(m.marked(h)) return false;
            for(int a=lo;a<=hi;++a) if(hall(a)) return true;
            return false;
        }
        for(int l=1;l>=0;--l) {
            if(l?j==0:i==0) continue;
            int x=l?12+j:i-1;
            if(!m.prior(x,h)) continue;
            int pos=fixed[x],r=rank,a=lo,b=hi;
            timeline[p-1]=pos;
            if(pos) {
                if(pos>=right || order[r]!=x) continue;
                a=max(a,pos-p+1-48);b=min(b,pos-p+1);
                --r;
            } else {
                pos=right-1;
                if(r>=0 && pos<=fixed[order[r]]) continue;
            }
            if(a<=b && pos>=p && walk(i-1+l,j-l,x,pos,r,a,b)) return true;
        }
        return false;
    }
    bool assign(int d,int lo,int hi) {
        if(d==m.ng) {
            copy(picked,picked+size,order);
            sort(order,order+size,[&](int i,int j){return fixed[i]<fixed[j];});
            return walk(13,18,-1,v.n+1,size-1,lo,hi);
        }
        const Set &c=*opts[d];
        for(const auto &candidate:c.candidates) {
            Bits bit=Bits(1)<<candidate.rank;
            if(used&bit) continue;
            int a=lo,b=hi;
            for(int k=0;k<c.k && a<=b;++k) {
                int x=c.id[k],p=candidate.loc[k];
                a=max(a,p-m.high[x]-48);b=min(b,p-m.low[x]);
                if(a>b) break;
                for(int u=0;u<size;++u) {
                    int y=picked[u],q=fixed[y];
                    if((x<13)==(y<13)) {
                        if(x>y ? p-q<x-y : q-p<y-x) {b=0;break;}
                    } else if((p<q && m.low[x]>=m.high[y]) ||
                              (p>q && m.low[y]>=m.high[x])) {b=0;break;}
                }
            }
            if(a>b) continue;
            for(int k=0;k<c.k;++k) {
                int x=c.id[k];picked[size++]=x;fixed[x]=candidate.loc[k];
            }
            used|=bit;
            if(assign(d+1,a,b)) return true;
            used^=bit;
            for(int k=0;k<c.k;++k) fixed[picked[--size]]=0;
        }
        return false;
    }
    bool run() {
        for(int j=0;j<m.ng;++j) {
            opts[j]=v.get(m.group[j]);
            if(opts[j]->candidates.empty()) return false;
        }
        sort(opts,opts+m.ng,[](auto x,auto y){return x->candidates.size()<y->candidates.size();});
        return assign(0,1,v.n-78);
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    string x,y,old;
    vector<Model> bank;
    while(cin>>x>>y) {
        if(old!=x+y) {
            Flags g;g.s=old=x+y;g.enumerate(0,0,0,0);
            bank.clear();bank.reserve(g.result.size());
            for(auto f:g.result) {bank.emplace_back();bank.back().build(old,f);}
        }
        vector<Panel> panels(9);
        for(auto &p:panels) p.read();
        bool hit=false;
        for(auto &m:bank) {
            for(auto &v:panels) if(Audit(m,v).run()) {hit=true;break;}
            if(hit) break;
        }
        cout<<bank.size()<<' '<<hit<<endl;
    }
}
