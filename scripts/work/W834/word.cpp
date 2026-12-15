// W834. One common word, including collisions, zero and nonunit coefficients.
// Each constraint has 1..3 distinct digit indices. Index n is a dummy fixed zero.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using U=uint32_t;
constexpr int N=84;
using State=array<U,N>;
inline int low(U x){return __builtin_ctz(x);}
inline int width(U x){return __builtin_popcount(x);}
double cpu(){return double(clock())/CLOCKS_PER_SEC;}
struct Stop{};
struct Relation {
    int a[3],w[3];
    U ok;
};
struct Search {
    int m,n;
    U full;
    vector<Relation> rows;
    vector<int> adj[N];
    int score[N]{};
    State witness;
    vector<unsigned char> proof;
    double end;
    int limit,splits=0;
    long long nodes=0;
    U image(U mask,int w) const {
        if(w==1)return mask;
        U r=0;
        for(;mask;mask&=mask-1)r|=1u<<((w*low(mask))%m);
        return r;
    }
    U sub(U u,U v) const {
        if(width(u)+width(v)>m)return full;
        U r=0;
        for(;v;v&=v-1){
            int k=low(v);
            r|=(u>>k)|(u<<(m-k));
            if((r&full)==full)return full;
        }
        return r&full;
    }
    void init(){
        full=(1u<<m)-1;
        for(int i=0;i<int(rows.size());i++)for(int x:rows[i].a)
            if(x!=n){adj[x].push_back(i);score[x]+=1000/width(rows[i].ok);}
    }
    bool visit(State d,int root=-1){
        if(((++nodes)&127)==1 && cpu()>end)throw Stop{};
        int stack[2][N],top[2]{};
        bool queued[N]{};
        auto push=[&](int a){
            if(!queued[a]){
                int k=width(d[a])>3;stack[k][top[k]++]=a;queued[a]=true;
            }
        };
        if(root<0)for(int x=0;x<n;x++)push(x);
        else push(root);
        while(top[0]||top[1]){
            int k=!top[0],x=stack[k][--top[k]];
            queued[x]=false;
            for(int index:adj[x]){
                const Relation& e=rows[index];
                U z[3];
                for(int j=0;j<3;j++)z[j]=image(d[e.a[j]],e.w[j]);
                for(int j=0;j<3;j++){
                    int v=e.a[j];if(v==n)continue;
                    U y=z[(j+1)%3],h=z[(j+2)%3];
                    if(width(y)>width(h))swap(y,h);
                    if(width(h)+width(e.ok)>m)continue;
                    U r=sub(sub(e.ok,y),h);
                    U old=d[v];
                    if(e.w[j]==1)d[v]&=r;
                    else for(U b=old;b;b&=b-1)
                        if(!(r&(1u<<((e.w[j]*low(b))%m))))d[v]&=~(b&-b);
                    if(!d[v]){proof.push_back(0);return false;}
                    if(d[v]!=old)push(v);
                }
            }
        }
        int target=-1,best=m+1,weight=-1;
        for(int v=0;v<n;v++){
            int t=width(d[v]);
            if(adj[v].empty()||t<=1||t>best)continue;
            int value=score[v];
            for(int j:adj[v]){
                int size=1;
                for(int u:rows[j].a)if(u!=v)size*=width(d[u]);
                value+=2000/size;
            }
            if(t<best||value>weight){target=v;best=t;weight=value;}
        }
        if(target<0){witness=d;return true;}
        if(splits==limit)throw Stop{};
        splits++;
        proof.push_back(target+1);
        for(U b=d[target];b;b&=b-1){
            d[target]=b&-b;
            if(visit(d,target))return true;
        }
        return false;
    }
};

// Check each proposed child from a fresh queue. A table lists allowed digits
// of one input for a given sum of the other two. No inverses, even mod 30.
struct Verify {
    struct Table { U accept[3][30]{}; };
    int n,m;
    double end;
    vector<Table> tests;
    vector<Relation> rows;
    vector<int> by[N];
    size_t cursor=0;
    void prepare(){
        tests.resize(rows.size());
        for(int i=0;i<int(rows.size());i++){
            auto &r=rows[i];
            for(int j=0;j<3;j++){
                if(r.a[j]!=n)by[r.a[j]].push_back(i);
                for(int s=0;s<m;s++)for(int x=0;x<m;x++)
                    if(r.ok&(1u<<((s+x*r.w[j])%m)))tests[i].accept[j][s]|=1u<<x;
            }
        }
    }
    void replay(const vector<unsigned char>& proof,State d,int changed=-1){
        if((cursor&127)==0 && cpu()>end)throw Stop{};
        assert(cursor<proof.size());
        int branch=int(proof[cursor++])-1;
        int q[N],a=0,b=0;
        bool dirty[N]{};
        auto put=[&](int x){
            if(!dirty[x]){dirty[x]=true;q[b++%N]=x;}
        };
        if(changed>=0)put(changed);
        else for(int v=0;v<n;v++)put(v);
        while(a<b){
            int u=q[a++%N];dirty[u]=false;
            for(int i:by[u]){
                auto &r=rows[i];
                for(int j=0;j<3;j++){
                    int x=r.a[j];if(x==n)continue;
                    int y=(j+1)%3,z=(j+2)%3;
                    if(width(d[r.a[y]])>width(d[r.a[z]]))swap(y,z);
                    U old=d[x],other=d[r.a[z]];
                    if(r.w[z]==1&&width(other)+width(r.ok)>m)continue;
                    for(U k=old;k;k&=k-1){
                        bool ok=false;
                        int t=low(k)*r.w[j];
                        for(U v=d[r.a[y]];v;v&=v-1)
                            if(tests[i].accept[z][(t+low(v)*r.w[y])%m]&other){ok=true;break;}
                        if(!ok)d[x]&=~(k&-k);
                    }
                    if(!d[x]){assert(branch<0);return;}
                    if(old!=d[x])put(x);
                }
            }
        }
        assert(branch>=0&&branch<n&&width(d[branch])>1);
        for(U k=d[branch];k;k&=k-1){d[branch]=k&-k;replay(proof,d,branch);}
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int m,n,count,cap;
    double seconds;
    while(cin>>m>>n>>count>>cap>>seconds){
        assert(m>=2&&m<=30&&n>=1&&n<N);
        Search t{}; Verify y{};
        t.m=y.m=m;t.n=y.n=n;t.limit=cap;
        for(auto ptr:{&t.rows,&y.rows}){
            ptr->resize(count);
            for(auto& row:*ptr){
                int len;cin>>len>>row.ok;
                assert(len>=1&&len<=3&&row.ok&&!(row.ok>>m));
                for(int j=0;j<3;j++){
                    if(j<len){
                        cin>>row.a[j]>>row.w[j];
                        assert(row.a[j]>=0&&row.a[j]<n&&row.w[j]>=1&&row.w[j]<m);
                        for(int k=0;k<j;k++)assert(row.a[k]!=row.a[j]);
                    }else{row.a[j]=n;row.w[j]=1;}
                }
            }
        }
        double start=cpu();t.end=y.end=start+seconds;
        int result=-1;
        State d;d.fill((1u<<m)-1);d[n]=1;
        try{
            t.init();
            if(t.visit(d))result=1;
            else{
                y.prepare();y.replay(t.proof,d);
                assert(y.cursor==t.proof.size()&&y.cursor==size_t(t.nodes));
                result=0;
            }
        }catch(Stop&){}
        if(cpu()>t.end)result=-1;
        cout<<result<<" "<<t.splits<<" "<<t.nodes<<" "<<y.cursor<<" "<<cpu()-start;
        if(result==1)for(int j=0;j<n;j++)cout<<" "<<low(t.witness[j]);
        cout<<endl;
    }
}
