// Pre-filter for exact free-cut internal cribs. A state always covers a
// contiguous interval and extends it by one nucleus at one of its ends.
#include <iostream>
#include <vector>
#include <algorithm>
#include <string>
#include <sstream>
#include <cmath>
#include <cassert>
#include <cstdint>
using namespace std;
using Row=vector<int>;
using Mask=uint64_t;
struct Span{
    int code;
    Mask raw;
};
struct Runo{
    vector<vector<Span>> cells;
    Row left;
    void append(string word,int mode){
        Row vs;
        for(int i=0;i<(int)word.size();++i)
            if(word[i]>='1' && word[i]<='9') vs.push_back(i);
        assert(!vs.empty());
        for(int i=0;i<(int)vs.size();++i){
            cells.emplace_back();
            left.push_back(i && vs[i-1]+1==vs[i]?left.back()+1:1);
            int code=0;
            for(int j=i;j<(int)vs.size() && vs[j]-vs[i]==j-i;++j){
                int first=i?vs[i-1]+1:0;
                int last=i?vs[i]:0;
                int stop=j+1==(int)vs.size()?word.size():vs[j+1];
                int begin=j+1==(int)vs.size()?stop:vs[j]+1;
                Mask possible=0;
                for(int l=first;l<=last;++l) for(int r=begin;r<=stop;++r){
                    Mask h=mode?3:7;
                    if(!mode) for(int a=l;a<r;++a) h=h*1099511628211ULL+word[a];
                    else for(int a=r-1;a>=l;--a) h=h*257+word[a];
                    possible|=Mask(1)<<((h^(h>>13))%64);
                }
                code=10*code+word[vs[j]]-'0';
                cells.back().push_back({code,possible});
            }
        }
    }
};
vector<Runo> book;
struct Step{int i,prev,l,r;bool right;};
struct Probe{
    int n,m,r;
    vector<Step> order;
    Row size,code;
    vector<Mask> mask;
    const Runo *t;
    long long nodes=0,hits=0,limit;
    Probe(const Row &y,int mode,long long cap){
        limit=cap;
        n=y.size();
        size.resize(n);
        code.resize(n);
        mask.resize(n);
        // Prefer early repeated positions. Costs affect traversal only.
        vector<vector<double>> dp(n,vector<double>(n+1));
        vector<Row> right(n,Row(n+1));
        for(int k=1;k<=n;++k) for(int a=0;a+k<=n;++a){
            int b=a+k,repeat=0;
            bool seen[83]={};
            for(int i=a;i<b;++i){
                repeat+=seen[y[i]];
                seen[y[i]]=true;
            }
            double cost=pow(mode?1.32:1.23,k)*pow(mode?.16:.09,repeat);
            if(k==1){dp[a][b]=cost;right[a][b]=!mode;continue;}
            if(dp[a][b-1]<dp[a+1][b] || (!mode && dp[a][b-1]==dp[a+1][b])){
                right[a][b]=1;
                dp[a][b]=cost+dp[a][b-1];
            }else dp[a][b]=cost+dp[a+1][b];
        }
        int a=0,b=n;
        while(a<b){
            bool d=right[a][b];
            int i=d?--b:a++;
            order.push_back({i,-1,min(a,i),n-max(b,i+1),d});
        }
        reverse(order.begin(),order.end());
        int prev[83];
        fill(prev,prev+83,-1);
        for(auto &s:order){
            s.prev=prev[y[s.i]];
            prev[y[s.i]]=s.i;
        }
    }
    void dfs(int j,int lo,int hi){
        if(++nodes>limit) throw overflow_error("cap");
        if(j==n){
            ++hits;
            cout<<r<<" "<<lo<<" ";
            for(int k:size) cout<<k;
            cout<<'\n';
            return;
        }
        auto &q=order[j];
        int i=q.i,a=q.prev;
        int available=q.right?min(m-hi-q.r,(int)t->cells[hi].size()):min(lo-q.l,t->left[lo-1]);
        int k=a<0?1:size[a];
        int end=a<0?available:min(k,available);
        for(;k<=end;++k){
            const auto &v=t->cells[q.right?hi:lo-k][k-1];
            if(a>=0 && code[a]!=v.code) continue;
            mask[i]=a<0?v.raw:(mask[a]&v.raw);
            if(!mask[i]) continue;
            size[i]=k;
            code[i]=v.code;
            dfs(j+1,q.right?lo:lo-k,q.right?hi+k:hi);
        }
    }
    void run(){
        auto &q=order[0];
        for(r=0;r<(int)book.size();++r){
            t=&book[r];
            m=t->cells.size();
            int cut=q.i+!q.right;
            for(int p=cut;p<=m-n+cut;++p) dfs(0,p,p);
        }
    }
};
int main(int argc,char **){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int mode=argc>1;
    string s;
    int n;
    cin>>n;
    getline(cin,s);
    book.resize(n);
    for(auto &r:book){
        getline(cin,s);
        istringstream f(s);
        while(f>>s) r.append(s,mode);
    }
    while(getline(cin,s)){
        istringstream f(s);
        long long cap;
        f>>cap;
        Row y;
        int i;
        while(f>>i) y.push_back(i);
        Probe probe(y,mode,cap);
        try{probe.run();}
        catch(overflow_error&){cout<<"CAP"<<endl;return 1;}
        cout<<"END "<<probe.nodes<<" "<<probe.hits<<endl;
    }
}
