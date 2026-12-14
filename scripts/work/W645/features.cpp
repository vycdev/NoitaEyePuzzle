#define LIB_W645
#include "opposite.cpp"
#include <stdexcept>
#include <array>
#include <map>
#include <set>
#include <numeric>

// AEIOUYÄÖÅ
int cls[2][10]={{0,1,2,4,8,16,16,1,8,1},{0,1,4,4,1,1,2,2,2,1}};
int category(int view,char c){
    string groups[2][5]={{"179","48","56","2","3"},{"1459","678","23","",""}};
    for(int k=0;k<5;++k)
        if(groups[view][k].find(c)!=string::npos) return 1<<k;
    abort();
}
struct Base{
    long long nodes=0;
    int mask[83],n,view;
    Row y;
    const Tape *t;
    int m;
    Base(Row z,int a):n(z.size()),view(a),y(z){fill(mask,mask+83,31);}
    void visit(){
        if(++nodes>20000000000LL) throw overflow_error("cap");
    }
};

struct Intersect:Base{
    using Base::Base;
    bool dfs(int j,int p){
        visit();
        if(j==n) return true;
        if(p+n-j>m) return false;
        int u=y[j],old=mask[u],v=0;
        for(int q=p;q<t->end[p];++q){
            v|=cls[view][t->text[q]-'0'];
            mask[u]=old&v;
            if(mask[u] && dfs(j+1,q+1)) return true;
        }
        mask[u]=old;
        return false;
    }
    bool exists(){
        for(auto &r:sides[0]){
            t=&r;
            m=t->text.size();
            for(int p=0;p+n<=m;++p) if(dfs(0,p)) return true;
        }
        return false;
    }
};

// For one representative, union over all possible letters. For two or
// more, retain every distinct ordered subsequence. No run can be skipped.
struct Subsets:Base{
    using Base::Base;
    struct Option{
        int count=0,x[6]={};
    };
    vector<vector<Option>> offers;
    bool dfs(int j,int p){
        visit();
        if(j==n) return true;
        if(p+n-j>m) return false;
        for(auto &v:offers[p]){
            if(j+v.count>n) continue;
            int k=0,save[6];
            while(k<v.count){
                int u=y[j+k];
                if(!(mask[u]&v.x[k])) break;
                save[k]=mask[u];
                mask[u]&=v.x[k++];
            }
            if(k==v.count && dfs(j+k,t->end[p])) return true;
            while(k>0){
                --k;
                mask[y[j+k]]=save[k];
            }
        }
        return false;
    }
    bool exists(){
        reverse(y.begin(),y.end());
        for(auto &r:sides[1]){
            t=&r;
            m=t->text.size();
            offers.assign(m,{});
            for(int p=0;p<m;++p){
                int len=t->end[p]-p;
                assert(len<=6);
                int vals[6]={},s=0;
                for(int k=0;k<len;++k){
                    vals[k]=category(view,t->text[p+k]);
                    s|=vals[k];
                }
                Option single;
                single.count=1;
                single.x[0]=s;
                offers[p].push_back(single);
                for(int subset=3;subset<(1<<len);++subset){
                    if(!(subset&(subset-1))) continue;
                    Option v;
                    for(int i=0;i<len;++i)
                        if(subset>>i&1) v.x[v.count++]=vals[i];
                    offers[p].push_back(v);
                }
            }
            // Any clipped placement can absorb unused vowels at both ends.
            for(int p=0;p+n<=m;p=t->end[p]) if(dfs(0,p)) return true;
        }
        return false;
    }
};

bool exhaustive(Row y,int view){
    auto &r=sides[0][0];
    int n=r.text.size(),m=y.size();
    for(int cuts=0;cuts<(1<<n);++cuts){
        vector<set<char>> chunks(1);
        for(int j=0;j<n;++j){
            chunks.back().insert(r.text[j]);
            if(j+1<n && ((cuts>>j&1)||r.end[j]==j+1)) chunks.emplace_back();
        }
        for(int s=0;s+m<=(int)chunks.size();++s){
            map<int,int> possible;
            bool ok=true;
            for(int j=0;j<m;++j){
                int seen=0;
                for(char c:chunks[s+j]) seen|=category(view,c);
                if(!possible.count(y[j])) possible[y[j]]=seen;
                else possible[y[j]]&=seen;
                if(!possible[y[j]]){ok=false;break;}
            }
            if(ok) return true;
        }
    }
    return false;
}
int main(int argc,char **){
    int a,b,count=0;
    while(cin>>a>>b && a>=0){
        input();
        auto y=eyes[0];
        for(int v:{0,1}){
            bool ok=count<96?exhaustive(y,v):count%2==0;
            assert(Intersect(y,v).exists()==ok);
            assert(Subsets(y,v).exists()==ok);
        }
        ++count;
    }
    assert(count==144);
    input();
    for(int v:{0,1}){
        int idx=0;
        for(auto y:eyes){
            auto begin=chrono::steady_clock::now();
            Intersect x(y,v);
            Subsets z(y,v);
            int result=-1;
            try{result=argc==1?x.exists():z.exists();} catch(overflow_error&){}
            cout<<v<<" "<<idx++<<" "<<result<<" "<<x.nodes+z.nodes<<" "
                <<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<endl;
        }
    }
}
