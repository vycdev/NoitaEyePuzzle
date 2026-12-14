#define LIB_W645
#include "opposite.cpp"
#include <numeric>
#include <map>
#include <stdexcept>
using namespace std;

struct Budget{
    static constexpr long long cap=20000000000LL;
    long long nodes=0;
    int max_depth=0;
    void enter(int depth){
        if(++nodes>cap) throw overflow_error("cap");
        max_depth=max(max_depth,depth);
    }
};
struct Forward:Budget{
    int n,limit;
    int prev[140],freq[140],peak[140],value[140];
    const Tape *t;
    bool dfs(int j,int p,int left){
        enter(j);
        if(j==n) return true;
        if(p+n-j>limit) return false;
        int v=0;
        for(int q=p;q<t->end[p];++q){
            v=10*v+(t->text[q]-'0');
            int a=prev[j];
            int old=a<0?0:peak[a];
            while(a>=0 && value[a]!=v) a=prev[a];
            freq[j]=a<0?1:freq[a]+1;
            peak[j]=max(old,freq[j]);
            int remaining=left-(old==peak[j]);
            if(remaining<0) continue;
            value[j]=v;
            if(dfs(j+1,q+1,remaining)) return true;
        }
        return false;
    }
    bool exists(const Row &y,int allowed){
        n=y.size();
        for(int j=0;j<n;++j){
            int k=j-1;
            while(k>=0 && y[k]!=y[j]) --k;
            prev[j]=k;
        }
        for(auto &r:sides[0]){
            t=&r;
            limit=t->text.size();
            for(int p=0;p+n<=limit;++p)
                if(dfs(0,p,allowed)) return true;
        }
        return false;
    }
};
struct Backward:Budget{
    int n,limit,jump[140],label[140],need[140],trail;
    int multiplicity[83]={},seq[83][140];
    const Tape *t;
    // Cost of the rank after exempting every occurrence but a largest equal subset.
    int loss(int u,int count){
        int best=0;
        for(int a=0;a<count;++a){
            int equal=0;
            for(int b=0;b<count;++b) equal+=seq[u][a]==seq[u][b];
            best=max(best,equal);
        }
        return count-best;
    }
    bool dfs(int j,int p,int left){
        enter(j);
        if(j==n) return p+trail<=limit;
        if(p+need[j]>limit) return false;
        int u=label[j],m=multiplicity[u],prior=loss(u,m);
        int last=p;
        for(int k=0;k<jump[j] && last<limit;++k) last=t->end[last];
        ++multiplicity[u];
        for(int s=p+jump[j];s<=last && s+need[j]-jump[j]<=limit;++s){
            int v=0;
            for(int q=s;q<t->end[s];++q){
                v=16*v+(t->text[q]-'0');
                seq[u][m]=v;
                int rem=left+prior-loss(u,m+1);
                if(rem>=0 && dfs(j+1,q+1,rem)) return true;
            }
        }
        --multiplicity[u];
        return false;
    }
    bool exists(Row y,int allowed){
        reverse(y.begin(),y.end());
        n=trail=0;
        for(int j=0;j<(int)y.size();++j){
            int u=y[j],f=count(y.begin(),y.end(),u);
            assert(f<=140);
            if(f==1){++trail;continue;}
            label[n]=u;
            jump[n]=trail;
            need[n++]=y.size()-j+trail;
            trail=0;
        }
        for(auto &r:sides[1]){
            t=&r;
            limit=t->text.size();
            for(int p=0;p+(int)y.size()<=limit;++p)
                if(dfs(0,p,allowed)) return true;
        }
        return false;
    }
};

int brute(Row y){
    const Tape &t=sides[0][0];
    int n=t.text.size(),m=y.size(),best=999;
    for(int mask=0;mask<(1<<n);++mask){
        vector<string> tokens;
        int last=0;
        for(int k=0;k<n;++k) if((mask>>k&1) || t.end[k]==k+1){
            tokens.push_back(t.text.substr(last,k+1-last));
            last=k+1;
        }
        for(int i=0;i+m<=(int)tokens.size();++i){
            map<int,map<string,int>> counts;
            for(int j=0;j<m;++j) ++counts[y[j]][tokens[i+j]];
            int cost=m;
            for(auto &entry:counts){
                int f=0;
                for(auto &p:entry.second) f=max(f,p.second);
                cost-=f;
            }
            best=min(best,cost);
        }
    }
    return best;
}
#ifndef FAULT_LIB
int main(int argc,char **){
    int a,b,count=0;
    while(cin>>a>>b && a>=0){
        input();
        Row y=eyes[0];
        int optimum=count<96?brute(y):(count%2?1:0);
        ++count;
        for(int k=0;k<=min(9,optimum+1);++k){
            assert(Forward().exists(y,k)==(k>=optimum));
            assert(Backward().exists(y,k)==(k>=optimum));
        }
    }
    input();
    int idx=0;
    for(auto &y:eyes){
        auto begin=chrono::steady_clock::now();
        Forward f;
        Backward b;
        int d=argc>1;
        int k=y.size()/20, result=-1;
        try{ result=d?b.exists(y,k):f.exists(y,k); }
        catch(overflow_error&){}
        cout<<idx++<<" "<<k<<" "<<result<<" "<<(d?b.nodes:f.nodes)<<" "
            <<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<endl;
    }
}
#endif
