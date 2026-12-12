// Cross-setting ambiguity of W478. Supplied settings and synthetic sources only.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using V=array<int,3>;
struct Arm{
    int op;
    string word[3];
    int mat[4][2][3][3]={};
    V key[45];
} arms[18];
int lengths[9];
constexpr int inf=100000;
using Costs=array<int,83>;
V literal(V x,int n,int t,const Arm& w,bool inverse){
    if(inverse){
        if(w.op==0){
            if(n>2){x[0]-=x[2];x[2]-=x[1];}
            if(n>1) x[1]-=x[0];
        }
        if(w.op==1){
            if(n>1) x[1]-=x[0];
            if(n>2){x[2]-=x[1];x[0]-=x[2];}
        }
        for(int i=0;i<n;i++) x[i]=(x[i]-w.key[t][i]+332)%83;
    }else{
        for(int i=0;i<n;i++) x[i]+=w.key[t][i];
        if(w.op==0){
            if(n>1) x[1]+=x[0];
            if(n>2){x[2]+=x[1];x[0]+=x[2];}
        }
        if(w.op==1){
            if(n>2){x[0]+=x[2];x[2]+=x[1];}
            if(n>1) x[1]+=x[0];
        }
        for(int i=0;i<n;i++) x[i]%=83;
    }
    return x;
}
V matrix(V x,int n,int t,const Arm& w,bool inverse){
    V y{};
    for(int i=0;i<n;i++){
        int acc=inverse?83-w.key[t][i]:0;
        for(int j=0;j<n;j++)
            acc+=w.mat[n][inverse][i][j]*(inverse?x[j]:x[j]+w.key[t][j]);
        y[i]=acc%83;
    }
    return y;
}
int mismatches(V x,V y,int n){
    int d=0;
    for(int i=0;i<n;i++){
        if(y[i]>=30) return inf;
        d+=x[i]!=y[i];
    }
    return d;
}
bool ok(V c,int n){
    return (n<2 || c[0]!=c[1]) && (n<3 || c[1]!=c[2]);
}
template<bool replay>
Costs advance(const Costs& prev,int n,int t,const Arm& a,const Arm& b){
    Costs ans,base;
    ans.fill(inf);
    if(replay){
        for(int j=0;j<83;j++){
            base[j]=inf;
            for(int i=0;i<83;i++) if(i!=j) base[j]=min(base[j],prev[i]);
        }
    }else{
        int u=min_element(prev.begin(),prev.end())-prev.begin();
        base.fill(prev[u]);
        base[u]=inf;
        for(int i=0;i<83;i++) if(u!=i) base[u]=min(base[u],prev[i]);
    }
    if(*min_element(base.begin(),base.end())>=inf) return ans;
    for(int i=0;i<30;i++) for(int j=0;j<(n>=2?30:1);j++) for(int k=0;k<(n>=3?30:1);k++){
        V x={i,j,k};
        V c=replay?matrix(x,n,t,a,false):literal(x,n,t,a,false);
        if(!ok(c,n)) continue;
        V y=replay?matrix(c,n,t,b,true):literal(c,n,t,b,true);
        int delta=mismatches(x,y,n);
        ans[c[n-1]]=min(ans[c[n-1]],base[c[0]]+delta);
    }
    return ans;
}
int minimum(const Costs& costs){
    int x=*min_element(costs.begin(),costs.end());
    return x>=inf?-1:x;
}
int brute4(const Arm& a,const Arm& b){
    int best=inf;
    for(int x=0;x<810000;x++){
        V p={x%30,x/30%30,x/900%30},q={x/27000,0,0};
        V c=literal(p,3,0,a,false),d=literal(q,1,1,a,false);
        if(c[0]==c[1]||c[1]==c[2]||c[2]==d[0]) continue;
        int cost=mismatches(p,literal(c,3,0,b,true),3)+mismatches(q,literal(d,1,1,b,true),1);
        best=min(best,cost);
    }
    return best>=inf?-1:best;
}
void finite(const Arm& a,const Arm& b,bool check){
    Costs cur{},rev{};
    int solution[9]={};
    for(int t=0;t<=45;t++){
        assert(cur==rev);
        if(t==1 && check) assert(minimum(advance<false>(cur,1,1,a,b))==brute4(a,b));
        for(int i=0;i<9;i++) if(t==lengths[i]/3){
            int w=lengths[i]%3;
            if(w){
                Costs u=advance<false>(cur,w,t,a,b),v=advance<true>(rev,w,t,b,a);
                assert(u==v);
                solution[i]=minimum(u);
            }else solution[i]=minimum(cur);
        }
        if(t<45){
            cur=advance<false>(cur,3,t,a,b);
            rev=advance<true>(rev,3,t,b,a);
        }
    }
    for(int d:solution) cout<<d<<" ";
    cout<<"\n";
}

struct Affine{
    int m[3][3]={},offset[3]={};
    void prepare(int n,int t,const Arm& a,const Arm& b){
        for(int i=0;i<n;i++){
            int u=83-b.key[t][i];
            for(int k=0;k<n;k++){
                for(int j=0;j<n;j++)
                    m[i][k]+=b.mat[n][1][i][j]*a.mat[n][0][j][k];
                m[i][k]%=83;
                u+=m[i][k]*a.key[t][k];
            }
            offset[i]=u%83;
        }
    }
    bool ordinary(V x,int n)const{
        for(int i=0;i<n;i++){
            int u=offset[i];
            for(int j=0;j<n;j++) u+=x[j]*m[i][j];
            if(u%83>=30) return false;
        }
        return true;
    }
};
void verse(const vector<int>& text,const Arm& a,const Arm& b){
    Affine composition[45][4];
    for(int t=0;t<45;t++) for(int n=1;n<=3;n++) composition[t][n].prepare(n,t,a,b);
    int totals[9]={},clean[9]={};
    int N=text.size();
    for(int start=0;start+97<=N;start++){
        bool valid[46]={true};
        int prev[46]={-1},groups=0;
        for(;groups<45 && start+3*groups+3<=N;groups++){
            int j=start+groups*3;
            V x={text[j],text[j+1],text[j+2]};
            auto c=literal(x,3,groups,a,false);
            auto y=literal(c,3,groups,b,true);
            bool pass=all_of(y.begin(),y.end(),[](int v){return v<30;});
            assert(pass==composition[groups][3].ordinary(x,3));
            assert(c==matrix(x,3,groups,a,false));
            if(groups && !pass) break;
            valid[groups+1]=valid[groups] && ok(c,3) && prev[groups]!=c[0];
            prev[groups+1]=c[2];
        }
        for(int i=0;i<9;i++){
            int t=lengths[i]/3,n=lengths[i]%3,j=start+t*3;
            if(t>groups || j+n>N) continue;
            bool good=valid[t];
            if(n){
                V x={text[j],n==2?text[j+1]:0,0};
                auto c=literal(x,n,t,a,false),y=literal(c,n,t,b,true);
                assert(c==matrix(x,n,t,a,false));
                bool pass=y[0]<30 && (n<2||y[1]<30);
                assert(pass==composition[t][n].ordinary(x,n));
                if(!pass) continue;
                good=good && ok(c,n) && prev[t]!=c[0];
            }
            totals[i]++;clean[i]+=good;
        }
    }
    for(int x:totals) cout<<x<<" ";
    for(int x:clean) cout<<x<<" ";
    cout<<"\n";
}

int main(){
    for(auto& a:arms){
        cin>>a.op>>a.word[0]>>a.word[1]>>a.word[2];
        for(int t=0;t<45;t++) for(int j=0;j<3;j++)
            a.key[t][j]=a.word[j][t%a.word[j].size()]-'A';
        for(int n=1;n<=3;n++) for(int d=0;d<2;d++) for(int i=0;i<n;i++)
            for(int j=0;j<n;j++) cin>>a.mat[n][d][i][j];
    }
    for(int& v:lengths){cin>>v;assert(97<=v && v<=135);}
    for(int i=0;i<18;i++) for(int j=i+1;j<18;j++)
        finite(arms[i],arms[j],i<3 && j>=3 && j<6);
    int n;
    while(cin>>n){
        vector<int> text(n);
        for(auto& x:text) cin>>x;
        for(int i=0;i<18;i++) for(int j=0;j<18;j++) if(i!=j) verse(text,arms[i],arms[j]);
    }
}
