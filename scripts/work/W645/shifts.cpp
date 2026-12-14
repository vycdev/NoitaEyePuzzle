#define LIB_W645
#include "opposite.cpp"
#include <map>
#include <set>
#include <array>
#include <stdexcept>
using namespace std;

struct Meter{
    long long visits=0;
    void add(long long k=1){
        visits+=k;
        if(visits>30000000000LL) throw overflow_error("cap");
    }
};
struct Edit{
    Meter *meter;
    int n,m;
    Row y;
    const Tape *t;
    int prior[140],path[140];
    void setup(const Row &z,Meter &b){
        meter=&b;
        y=z;
        n=y.size();
        for(int i=0;i<n;++i){
            int k=i-1;
            while(k>=0 && y[k]!=y[i]) --k;
            prior[i]=k;
        }
    }
    // 'except' is the omitted or substituted payload position, if any.
    bool dfs(int i,int p,bool free,int except){
        meter->add();
        if(i==n) return true;
        if(m-p+free<n-i) return false;
        int k=prior[i];
        if(k>=0 && k==except) k=prior[k];
        int want=k<0?0:path[k],v=0;
        if(free && dfs(i+1,p,false,i)) return true;
        if(p==m) return false;
        for(int q=p;q<t->end[p];++q){
            v=10*v+(t->text[q]-'0');
            if(!want || want==v){
                path[i]=v;
                if(dfs(i+1,q+1,free,except)) return true;
            }
            if(free){
                if(dfs(i,q+1,false,-1)) return true;
                if(dfs(i+1,q+1,false,i)) return true;
            }
        }
        return false;
    }
    bool check(const Tape &r,int p){
        t=&r;
        m=t->text.size();
        return dfs(0,p,true,-1);
    }
};

struct Variants{
    Meter *meter;
    vector<Decision> versions;
    void setup(const Row &y,Meter &b){
        meter=&b;
        set<Row> seen;
        auto put=[&](Row z){
            map<int,int> first;
            for(int i=0;i<(int)z.size();++i){
                auto it=first.emplace(z[i],i);
                z[i]=it.first->second;
            }
            if(!seen.insert(z).second) return;
            versions.emplace_back();
            auto &v=versions.back();
            v.total=z.size();
            int prev=-1;
            for(int i=0;i<v.total;++i){
                if(count(z.begin(),z.end(),z[i])==1) continue;
                v.id.push_back(z[i]);
                v.gap.push_back(i-prev-1);
                ++v.depth;
                prev=i;
            }
            v.gap.push_back(v.total-prev-1);
        };
        put(y);
        for(int i=0;i<(int)y.size();++i){
            Row z=y;
            z.erase(z.begin()+i);
            put(z);
            z=y;
            z[i]=222;
            put(z);
            z=y;
            z.insert(z.begin()+i,222);
            put(z);
        }
        // Extra source token at the free outer end can always be clipped.
    }
    bool check(const Tape &r,int p){
        for(auto &v:versions){
            v.t=&r;
            v.limit=r.text.size();
            if(p+v.total>v.limit) continue;
            v.nodes=0;
            bool ok=v.dfs(0,p);
            meter->add(v.nodes);
            if(ok){
                for(int u:v.id) v.width[u]=0;
                return true;
            }
        }
        return false;
    }
};

int pressure(Row y){
    int cost=0;
    set<int> seen;
    for(int i=0;i<(int)y.size();++i)
        if(!seen.insert(y[i]).second) cost+=max(1,45-i);
    return cost;
}

template<class T>
array<long long,3> joins(const Row &y,int cut,Meter &b){
    Row left(y.begin(),y.begin()+cut),right(y.begin()+cut,y.end());
    reverse(left.begin(),left.end());
    T h[2];
    h[0].setup(right,b);
    h[1].setup(left,b);
    int d=pressure(left)>pressure(right);
    long long total=0,passed=0;
    for(int r=0;r<(int)sides[0].size();++r){
        int m=sides[0][r].text.size();
        for(int p=cut-1;p<=m-(int)right.size()+1;++p){
            int starts[2]={p,m-p};
            if(!h[d].check(sides[d][r],starts[d])) continue;
            ++passed;
            total+=h[1-d].check(sides[1-d][r],starts[1-d]);
        }
    }
    return {d,passed,total};
}

// Independent small check by full divisions and dropping, ignoring or
// retaining one token on either side of a proposed alignment.
bool aligned(Row y,vector<string> x){
    int m=x.size(),n=y.size();
    if(abs(m-n)>1) return false;
    for(int skip=0;skip<=max(m,n);++skip){
        auto a=y;
        auto t=x;
        if(skip<max(m,n)){
            if(m>=n) t.erase(t.begin()+skip);
            if(n>=m) a.erase(a.begin()+skip);
        }
        if(a.size()!=t.size()) continue;
        bool ok=true;
        for(int i=0;i<(int)a.size();++i) for(int j=0;j<i;++j)
            if(a[i]==a[j] && t[i]!=t[j]) ok=false;
        if(ok) return true;
    }
    return false;
}
int tiny(Row y,int cut){
    const Tape &r=sides[0][0];
    int m=r.text.size();
    set<int> valid;
    for(int mask=0;mask<1<<(m-1);++mask){
        vector<string> t;
        vector<int> endpoints={0};
        for(int i=1;i<=m;++i) if(r.end[i-1]==i || (mask>>(i-1)&1)){
            t.push_back(r.text.substr(endpoints.back(),i-endpoints.back()));
            endpoints.push_back(i);
        }
        int n=t.size();
        for(int j=cut-1;j<=n-(int)y.size()+cut+1;++j){
            int p=endpoints[j];
            if(valid.count(p)) continue;
            bool ok=false;
            for(int i=max(0,j-cut-1);i<=j-cut+1;++i)
                if(aligned(Row(y.begin(),y.begin()+cut),vector<string>(t.begin()+i,t.begin()+j))) ok=true;
            if(ok) for(int k=j+y.size()-cut-1;k<=min(n,j+(int)y.size()-cut+1);++k)
                if(aligned(Row(y.begin()+cut,y.end()),vector<string>(t.begin()+j,t.begin()+k))) valid.insert(p);
        }
    }
    return valid.size();
}
int main(int argc,char **){
    int a,b,z=0;
    while(cin>>a>>b && a>=0){
        input();
        if(z++>=96) continue;
        auto y=eyes[0];
        Meter meter;
        int c=z%2+4;
        auto one=joins<Edit>(y,c,meter);
        auto two=joins<Variants>(y,c,meter);
        assert(one==two && one[2]==tiny(y,c));
    }
    input();
    int idx=0;
    for(auto y:eyes){
        cin>>a>>b;
        assert(cin && a+b<(int)y.size());
        Row cuts={(a+(int)y.size()-b)/2};
        if(a+b+1==(int)y.size()) cuts={a,a+1};
        for(int c:cuts){
            Meter meter;
            auto begin=chrono::steady_clock::now();
            array<long long,3> h;
            try{h=argc==1?joins<Edit>(y,c,meter):joins<Variants>(y,c,meter);}
            catch(overflow_error&){h={-1,-1,-1};}
            cout<<idx<<" "<<c<<" "<<h[0]<<" "<<h[1]<<" "<<h[2]<<" "<<meter.visits<<" "
                <<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<endl;
        }
        ++idx;
    }
}
