// Two routes: forward min-cost and backward feasibility by error budget.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
#include <array>
using namespace std;
using Bits = unsigned __int128;
using Row = vector<int>;
const Bits all=(Bits(1)<<83)-1;
Bits bit(int x){return Bits(1)<<x;}
int marker, indexOf[83];
bool allowed[83];
int shiftAt[135], feedback;
Bits before[135][83];
vector<int> after[135][83];

void init(int arm){
    string u[]={"EYE","KNOWER","A"}, v[]={"KNOWER","EYE","TREBLEEYEKNOWER"};
    feedback=arm%2;
    int a=arm/2,s=0;
    for(int t=0;t<135;t++){
        s=(s+u[a][t%u[a].size()]-65)%83;
        shiftAt[t]=s+v[a][t%v[a].size()]-65;
        for(int y=0;y<83;y++){
            before[t][y]=0;
            after[t][y].clear();
            for(int x=0;x<83;x++){
                int prev=t==0?marker:x;
                int p=(indexOf[y]+249-shiftAt[t]-(t?feedback*x:0))%83;
                if(prev!=y && allowed[p]){
                    before[t][y]|=bit(x);
                    after[t][y].push_back(x);
                }
            }
        }
    }
}

int forward(const Row& c,int l,int r){
    array<int,83> cost,next;
    for(int x=0;x<83;x++){
        if(l==0) cost[x]=x==marker?0:999;
        else cost[x]=x==(l==1?marker:c[l-2])?999:(x!=c[l-1]);
    }
    for(int t=l;t<r;t++){
        for(int y=0;y<83;y++){
            int m=999;
            for(int x:after[t][y]) m=min(m,cost[x]);
            next[y]=m+(c[t]!=y);
        }
        cost=next;
    }
    int ans=999;
    for(int y=0;y<83;y++) ans=min(ans,cost[y]+(r<(int)c.size() && y==c[r]));
    return ans;
}

Bits predecessors(Bits ys,int t,bool constrained){
    if(!ys) return 0;
    if(!constrained) return ys&(ys-1)?all:all^ys;
    Bits out=0;
    while(ys && out!=all){
        auto low=(unsigned long long)ys;
        int j=low?__builtin_ctzll(low):64+__builtin_ctzll((unsigned long long)(ys>>64));
        out|=before[t][j];
        ys&=ys-1;
    }
    return out;
}

int reverseBudget(const Row& c,int l,int r,int cap){
    // Full suffix, includes both unconstrained flanks, at most e edits.
    vector<Bits> ok(cap+1,all);
    for(int t=(int)c.size()-1;t>=0;t--){
        bool inside=l<=t && t<r;
        Bits keep=bit(c[t]);
        for(int e=cap;e>=0;e--){
            Bits ys=(ok[e]&keep) | (e?ok[e-1]:0);
            ok[e]=predecessors(ys,t,inside);
        }
    }
    for(int e=0;e<=cap;e++) if(ok[e]&bit(marker)) return e;
    return cap+1;
}

int main(){
    cin>>marker;
    for(int &v:indexOf) cin>>v;
    Row rows[9];
    for(auto &c:rows){
        int n; cin>>n;
        c.resize(n);
        for(int &v:c) cin>>v;
    }
    for(int p=0;p<3;p++){
        for(auto &v:allowed) cin>>v;
        for(int arm=0;arm<6;arm++){
            init(arm);
            int n; cin>>n;
            Row plant(n);
            for(auto &x:plant) cin>>x;
            assert(cin && forward(plant,0,n)==0 && reverseBudget(plant,0,n,0)==0);
            for(int j:{0,n-1}){
                int old=plant[j];
                for(int x=0;x<83;x++){
                    plant[j]=x;
                    int d=forward(plant,0,n);
                    assert(d<=1 && reverseBudget(plant,0,n,1)==d);
                }
                plant[j]=old;
            }
            for(int l=0;l<2;l++) for(int r=l+1;r<=2;r++){
                Row test={rows[0][0],rows[0][1]};
                int best=99;
                for(int a=0;a<83;a++) for(int b=0;b<83;b++){
                    if(marker==a || a==b) continue;
                    if(l==0 && !allowed[(indexOf[a]+166-shiftAt[0])%83]) continue;
                    if(r==2 && !allowed[(indexOf[b]+249-feedback*a-shiftAt[1])%83]) continue;
                    best=min(best,(test[0]!=a)+(test[1]!=b));
                }
                assert(best==forward(test,l,r) && best==reverseBudget(test,l,r,2));
            }
            for(int width:{24,40,64,0}){
                for(auto &c:rows){
                    int w=width?width:c.size(),best=999;
                    for(int l=0;l+w<=(int)c.size();l++){
                        int d=forward(c,l,l+w);
                        assert(d==reverseBudget(c,l,l+w,d));
                        best=min(best,d);
                    }
                    cout<<best<<' ';
                }
                cout<<'\n';
            }
        }
    }
}
