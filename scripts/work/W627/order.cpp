#include <algorithm>
#include <cassert>
#include <chrono>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using V=vector<int>;
using Matrix=vector<V>;
const int power[]={1,10,100,1000,10000};
const int INF=100000;
struct State{int n=0,total=0,steps[5],value[5],depth[5];};
State states[100000];
void init(){
    for(int m=0;m<100000;m++){
        auto &s=states[m];
        for(int j=0;j<5;j++){
            int k=m/power[j]%10;
            s.total+=k;
            if(k<9){
                s.steps[s.n]=power[j];s.value[s.n]=j;s.depth[s.n++]=k;
            }
        }
    }
}
vector<V> suffix;
int dp(const Matrix& w,const Matrix& fb,int mask){
    V next(100000),cur(100000);
    for(int t=int(fb.size())-1;t>=0;t--){
        int seed[5][9];
        for(int j=0;j<5;j++)for(int k=0;k<9;k++)
            seed[j][k]=w[t][9*j+((mask>>j)&1?8-k:k)];
        for(int m=0;m<100000;m++){
            auto &s=states[m];
            int lo=s.n==4?max(0,t-s.total):0;
            int best=s.n<5?next[m]+fb[t][lo]:INF;
            for(int i=0;i<s.n;i++)
                best=min(best,next[m+s.steps[i]]+seed[s.value[i]][s.depth[i]]);
            cur[m]=best;
        }
        next.swap(cur);
        if(t<int(suffix.size()))suffix[t]=next;
    }
    return next[0];
}
struct Prefix{
    int lane[5][140]={},length[5]={},mask=0,budget=0,maxdepth=0;
    long long calls=0;
    Matrix edges;
    const Matrix &w;
    Prefix(const Matrix &data):w(data){}
    bool reject(int t,int m,int paid){
        if(paid+suffix[t][m]>budget)return true;
        maxdepth=max(t,maxdepth);
        if(t+1==int(suffix.size()) || ++calls>10000000)return false;
        for(int j=0;j<5;j++){
            int k=length[j];
            int x=k<9?w[t][9*j+((mask>>j)&1?8-k:k)]:edges[t][lane[j][k-9]];
            lane[j][length[j]++]=t;
            bool ok=reject(t+1,m+(k<9?power[j]:0),paid+x);
            length[j]--;
            if(!ok)return false;
        }
        return true;
    }
};
int main(){
    init();
    auto start=chrono::steady_clock::now();
    ifstream dual("results/work/W627/fixed.txt");
    string tag,d,f,id,kind;
    int r,h;
    while(cin>>tag>>r>>h>>d>>f){
        Matrix rows(r);
        int n=0;
        for(auto &row:rows){
            int k;cin>>k;
            n=max(n,k);row.resize(k);for(int &x:row)cin>>x;
        }
        if(r==1)continue;
        V price(n);
        for(int b=0;b<2;b++){
            int x;
            dual>>id>>kind>>x;
            assert(id==tag && kind==(b?"P":"C"));
            for(int j=0;j<2*n+45;j++){
                dual>>x;
                if(!b && j>=n && j<2*n){
                    assert(x<=0 && x%10000==0);
                    price[j-n]=-x/10000;
                }
            }
        }
        if(tag!="014" && tag!="018" && tag!="EN0" && tag!="FI40" && tag!="conflict")continue;
        if(tag=="018"){price[1]++;}
        Matrix w(n,V(45));
        Matrix fb(n,V(n+1,INF));
        for(int t=0;t<n;t++){
            auto cost=[&](int origin,int seed){
                int c=0;
                for(auto &row:rows)if(t<int(row.size()))
                    c+=(row[t]+166-(origin<0?seed:row[origin]))%83>=30;
                return c;
            };
            for(int u=t-9;u>=0;u--)fb[t][u]=min(fb[t][u+1],price[u]+cost(u,0));
            for(int j=0;j<5;j++){
                string name=string("eyespot_")+char('a'+j);
                for(int k=0;k<9;k++)w[t][9*j+k]=cost(-1,name[k]);
            }
        }
        Prefix tree(w);
        if(tag=="018"){
            suffix.resize(55);
            tree.edges=Matrix(n,V(n));
            for(int t=0;t<n;t++)for(int u=0;u<t;u++){
                int x=price[u];
                for(auto &row:rows)if(t<int(row.size()))x+=(row[t]+83-row[u])%83>=30;
                tree.edges[t][u]=x;
            }
        }
        int base=accumulate(price.begin(),price.end(),0);
        cout<<tag<<" "<<base;
        for(int mask=0;mask<(h?32:1);mask++){
            int ans=dp(w,fb,mask)-base;
            if(!h)assert(ans<=0);
            if(tag=="018" && ans<=31){
                tree.mask=mask;tree.budget=31+base;tree.calls=0;tree.maxdepth=0;
                bool ok=tree.reject(0,0,0);
                assert(ans==31 && ok);
                cerr<<mask<<" "<<ok<<" "<<tree.calls<<" "<<tree.maxdepth<<endl;
            }
            cout<<" "<<ans;
        }
        cout<<endl;
        suffix.clear();
    }
    cerr<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
    return 0;
}
