// Threshold-only search for a gapped match of length <=79. Flag DAGs
// determine allowed event orders. Tuples of repeated sites are cached
// by occurrence positions, independently of the flag vector.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
using U=uint32_t;
struct Tuple {
    int r,k;
    int pos[5];
};
struct Family {
    vector<int> ids;
    vector<Tuple> rows;
};
struct Panel {
    int m,w[161];
    vector<int> by[83];
    unordered_map<U,Family> cache;
    void read() {
        cin>>m;
        for(int p=1;p<=m;++p) {
            cin>>w[p];by[w[p]].push_back(p);
        }
    }
    void form(Family &f,Tuple &t) {
        int i=t.k;
        if(i==int(f.ids.size())) { f.rows.push_back(t);return; }
        int id=f.ids[i],s=id<13?id:id-13;
        for(int p:by[t.r]) {
            if(p<=s || p+(id<13?12:30)-id>m) continue;
            bool ok=true;
            for(int j=0;j<i;++j) {
                int h=f.ids[j];
                if(p==t.pos[j] || abs(p-t.pos[j])>=79 ||
                   ((h<13)==(id<13) && p-t.pos[j]<id-h)) {ok=false;break;}
            }
            if(!ok) continue;
            t.pos[i]=p; ++t.k;
            form(f,t); --t.k;
        }
    }
    Family *options(U mask) {
        auto pr=cache.try_emplace(mask);
        Family &f=pr.first->second;
        if(pr.second) {
            for(U b=mask;b;b&=b-1) f.ids.push_back(__builtin_ctz(b));
            assert(f.ids.size()<=5);
            for(int r=0;r<83;++r) if(by[r].size()>=f.ids.size()) {
                Tuple t{r,0,{}};
                form(f,t);
            }
        }
        return &f;
    }
};
struct Query {
    string s;
    U f;
    int lower[31],upper[31];
    U groups[16];int total=0;
    bool possible[14][19][2]{};
    bool flag(int x) const {return (f>>x)&1;}
    bool legal(int i,int j,int h,int x) const {
        return flag(x)==(i+j>0 && s[x]==s[h] && !flag(h));
    }
    bool build(int i,int j,int l,bool known[14][19][2]) {
        bool &ok=possible[i][j][l];
        if(known[i][j][l]) return ok;
        known[i][j][l]=true;
        if(i+j==31) return ok=true;
        int h=l?12+j:i-1;
        for(int a=0;a<2;++a) {
            if(a?j==18:i==13) continue;
            int x=a?13+j:i;
            if(legal(i,j,h,x) && build(i+1-a,j+a,a,known)) {
                ok=true;
                lower[x]=min(lower[x],i+j); upper[x]=max(upper[x],i+j);
            }
        }
        return ok;
    }
    void setup(const string &text,U mask) {
        s=text; f=mask;
        fill(lower,lower+31,31);fill(upper,upper+31,-1);
        bool seen[14][19][2]{};
        assert(build(0,0,0,seen));
        U cls[52]{};
        for(int i=0;i<31;++i) {
            assert(lower[i]<=upper[i]);
            cls[s[i]-65+26*flag(i)]|=1u<<i;
        }
        for(U t:cls) if(__builtin_popcount(t)>1) groups[total++]=t;
    }
};
struct Match {
    const Query &q;
    Panel &v;
    Family *choice[16];
    int fixed[31]{},id[31],occupied[31],used[83]{},placed[31],count=0;
    int low[31],high[31],taken[83],ix[31],seen[83],stamp=0;
    int64_t tests=0;
    U path=0;
    Match(const Query &g,Panel &p):q(g),v(p){}
    bool augment(int j){
        for(int p=low[j];p<high[j];++p) {
            int r=v.w[p];
            if(used[r] || seen[r]==stamp) continue;
            seen[r]=stamp;
            if(taken[r]<0 || augment(taken[r])) {taken[r]=j;ix[j]=p;return true;}
        }
        return false;
    }
    bool complete(int start){
        fill(taken,taken+83,-1);fill(seen,seen+83,-1);
        int right=min(v.m+1,start+79);
        for(int i=0;i<31;++i) ix[i]=fixed[id[i]];
        for(int i=0;i<31;++i) if(!ix[i]) {
            int k=i+1;
            while(k<31 && !ix[k]) ++k;
            for(int j=i;j<k;++j) {
                low[j]=i?ix[i-1]+1:start;
                high[j]=k<31?ix[k]:right;
                ++stamp;
                if(!augment(j)) return false;
            }
            i=k-1;
        }
        // Later augmentations can change selections within an earlier gap.
        for(int i=0;i<31;++i) if(!fixed[id[i]]) {
            int k=i+1;
            while(k<31 && !fixed[id[k]]) ++k;
            sort(ix+i,ix+k);
            i=k-1;
        }
        return true;
    }
    bool walk(int a,int b,int h,int prev,int rank,int lo,int hi,U bits){
        int j=a+b;
        if(j==31) {
            for(int s=hi;s>=lo;--s) if(complete(s)) {path=bits;return true;}
            return false;
        }
        for(int l=0;l<=1;++l) {
            if(l?b==18:a==13) continue;
            int x=l?13+b:a;
            if(!q.possible[a+1-l][b+l][l] || !q.legal(a,b,h,x)) continue;
            int p=fixed[x],r=rank,i=lo,k=hi;
            if(p) {
                if(occupied[r]!=p || p<=prev) continue;
                i=max(i,p-j-48); k=min(k,p-j);
                ++r;
            } else {
                p=prev+1;
                if(r<count && occupied[r]<=p) continue;
            }
            id[j]=x;
            if(i<=k && walk(a+1-l,b+l,x,p,r,i,k,bits|(U(l)<<j))) return true;
        }
        return false;
    }
    bool choose(int k,int lo,int hi) {
        if(k==q.total) {
            for(int j=0;j<count;++j) occupied[j]=fixed[placed[j]];
            sort(occupied,occupied+count);
            return walk(0,0,0,0,0,lo,hi,0);
        }
        auto &c=*choice[k];
        for(auto &t:c.rows) {
            ++tests;
            if(used[t.r]) continue;
            int l=lo,h=hi;
            for(int j=0;j<t.k;++j) {
                int x=c.ids[j],p=t.pos[j];
                l=max(l,p-q.upper[x]-48);
                h=min(h,p-q.lower[x]);
                if(l>h) break;
                for(int u=0;u<count;++u) {
                    int y=placed[u],d=p-fixed[y];
                    if((x<13)==(y<13)) {
                        if(x>y ? d<x-y : d>x-y) {h=0;break;}
                    } else if((q.lower[x]>=q.upper[y] && d<max(1,q.lower[x]-q.upper[y])) ||
                              (q.upper[x]<=q.lower[y] && -d<max(1,q.lower[y]-q.upper[x]))) {
                        h=0;break;
                    }
                }
                if(l>h) break;
            }
            if(l>h) continue;
            for(int j=0;j<t.k;++j) {
                int x=c.ids[j];fixed[x]=t.pos[j];placed[count++]=x;
            }
            used[t.r]=1;
            if(choose(k+1,l,h)) return true;
            used[t.r]=0;count-=t.k;
            for(int x:c.ids) fixed[x]=0;
        }
        return false;
    }
    bool solve(){
        for(int j=0;j<q.total;++j) {
            choice[j]=v.options(q.groups[j]);
            if(choice[j]->rows.empty()) return false;
        }
        sort(choice,choice+q.total,[](auto x,auto y){return x->rows.size()<y->rows.size();});
        return choose(0,1,v.m-30);
    }
};
vector<U> masks(const string &s) {
    using Set=unordered_set<U>;
    Set grid[14][19][2];
    grid[0][0][0].insert(0);
    for(int i=0;i<=13;++i) for(int j=0;j<=18;++j) for(int l=0;l<2;++l) {
        int prev=l?12+j:i-1;
        for(U f:grid[i][j][l]) for(int r=0;r<2;++r) {
            if(r?j==18:i==13) continue;
            int x=r?13+j:i;
            bool flag=(i+j && s[prev]==s[x] && !(f&(1u<<prev)));
            grid[i+1-r][j+r][r].insert(f|(U(flag)<<x));
        }
    }
    auto &a=grid[13][18][0],&b=grid[13][18][1];
    a.insert(b.begin(),b.end());
    vector<U> v(a.begin(),a.end());
    sort(v.begin(),v.end(),[](U x,U y){
        int i=__builtin_popcount(x),j=__builtin_popcount(y);
        return i==j?x<y:i>j;
    });
    return v;
}
int main() {
    ios::sync_with_stdio(false);cin.tie(nullptr);
    string x,y,previous;
    vector<Query> queries;
    int n;
    while(cin>>x>>y>>n) {
        if(x+y!=previous) {
            previous=x+y;
            auto list=masks(previous);
            queries.clear();
            queries.reserve(list.size());
            for(auto f:list) {queries.emplace_back();queries.back().setup(previous,f);}
        }
        vector<Panel> panels(n);
        for(auto &p:panels) p.read();
        int64_t tests=0,cases=0;
        bool hit=false;
        for(auto &q:queries) {
            for(int j=0;j<n;++j) {
                Match m(q,panels[j]);
                ++cases;
                hit=m.solve();
                tests+=m.tests;
                if(hit) {
                    cout<<j<<' '<<m.path;
                    for(int i:m.ix) cout<<' '<<i;
                    break;
                }
            }
            if(hit) break;
        }
        if(!hit) cout<<-1;
        cout<<' '<<queries.size()<<' '<<cases<<' '<<tests<<endl;
    }
}
