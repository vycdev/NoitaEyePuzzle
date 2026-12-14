#define LIB_W645
#include "opposite.cpp"
#include <stdexcept>
using namespace std;

struct Full{
    const Tape *t;
    Row y;
    int r,n,m,d,s,a;
    int sizes[140],mask[83];
    long long visits=0;
    vector<string> records;
    void enumerate(int j,int p){
        if(++visits>20000000000LL) throw overflow_error("node cap");
        if(j==n){
            if(records.size()>=100000) throw overflow_error("path cap");
            ostringstream str;
            str<<a<<" "<<r<<" "<<(d?m-p:s)<<" ";
            for(int i=0;i<n;++i) str<<sizes[d?n-1-i:i];
            records.push_back(str.str());
            return;
        }
        if(p+n-j>m) return;
        int u=y[j],old=mask[u],v=0;
        for(int q=p;q<t->end[p];++q){
            int digit=t->text[q]-'1';
            v|=1<<((a==0?"012344030":"022001110")[digit]-'0');
            mask[u]=old&v;
            sizes[j]=q+1-p;
            if(mask[u]) enumerate(j+1,q+1);
        }
        mask[u]=old;
    }
    void run(int idx,int view,int direction){
        a=view;
        d=direction;
        y=eyes[idx];
        n=y.size();
        if(d) reverse(y.begin(),y.end());
        fill(mask,mask+83,31);
        for(r=0;r<(int)sides[d].size();++r){
            t=&sides[d][r];
            m=t->text.size();
            for(s=0;s+n<=m;++s) enumerate(0,s);
        }
        sort(records.begin(),records.end());
        cerr<<idx<<" "<<a<<" "<<d<<" "<<visits<<" "<<records.size()<<endl;
    }
};
int main(){
    int a,b;
    while(cin>>a>>b && a>=0) input();
    input();
    auto begin=chrono::steady_clock::now();
    int idx;
    while(cin>>a>>idx){
        Full f,g;
        f.run(idx,a,0);
        g.run(idx,a,1);
        assert(f.records==g.records && !f.records.empty());
        for(auto &s:f.records) cout<<idx<<" "<<s<<'\n';
    }
    cerr<<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<endl;
}
