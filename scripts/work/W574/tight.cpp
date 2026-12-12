// Reverse traversal with suffix sums of valid terms and invalid term counts.
// Every ordered coefficient comparison is evaluated.
#include <iostream>
#include <vector>
#include <array>
#include <algorithm>
#include <cassert>
using namespace std;
using I=long long;
constexpr int lengths[]={98,102,117,101,136,123,118,119,113};
struct Language{
    int n;
    vector<int> table;
    void read(){
        cin>>n;
        table.resize(n*n*n*n);
        for(int& v:table)cin>>v;
    }
    int value(int a,int b,int c,int d)const{
        if(a>=n||b>=n||c>=n||d>=n)return 0;
        return table[d+n*(c+n*(b+n*a))];
    }
};
using Vec=array<I,140>;
// Best/worst walk of r tetragrams, with free endpoints.
Vec extreme(const Language& lm, int sign, bool backwards){
    int n=lm.n;
    vector<I> state(n*n*n),next(state.size());
    Vec ans{};
    for(int r=1;r<=135;r++){
        fill(next.begin(),next.end(),-10000000000LL);
        for(int i=0;i<n;i++)for(int j=0;j<n;j++)
        for(int k=0;k<n;k++)for(int l=0;l<n;l++){
            int u=(i*n+j)*n+k,v=(j*n+k)*n+l;
            if(backwards)swap(u,v);
            next[v]=max(next[v],state[u]+sign*lm.value(i,j,k,l));
        }
        ans[r]=*max_element(next.begin(),next.end());
        next.swap(state);
    }
    return ans;
}
constexpr I low=-100000000000LL;
int main(){
    Language model[2];
    Vec highs[2],loss[2];
    for(int l=0;l<2;l++){
        model[l].read();
        highs[l]=extreme(model[l],1,false);
        loss[l]=extreme(model[l],-1,false);
        assert(highs[l]==extreme(model[l],1,true));
        assert(loss[l]==extreme(model[l],-1,true));
        for(auto z:highs[l])cout<<z<<" ";
        cout<<endl;
        for(auto z:loss[l])cout<<z<<" ";
        cout<<endl;
    }
    int l,r;
    while(cin>>l>>r){
        vector<vector<int>> book(r);
        vector<vector<I>> suffix(r);
        for(int k=0;k<r;k++){
            int n;cin>>n;
            auto& x=book[k];x.resize(n);
            for(auto& q:x)cin>>q;
            auto& s=suffix[k];s.resize(n+1);
            for(int j=n-4;j>=0;j--)
                s[j]=s[j+1]+model[l].value(x[j],x[j+1],x[j+2],x[j+3]);
        }
        I worst;cin>>worst;
        Vec overall;overall.fill(low);
        array<array<int,5>,140> winners{};
        for(int a=8;a>=1;a--)for(int b=8;b>=1;b--)
        for(int c=8;c>=1;c--)for(int d=8;d>=1;d--){
            if(a==c && b==d)continue;
            Vec g[2];
            for(auto& gain:g){gain.fill(low);gain[0]=gain[2]=0;}
            for(int k=0;k<r;k++){
                const auto& x=book[k];int n=x.size();
                const auto& T=suffix[k];
                vector<int> y(n);
                vector<I> delta(n+1);
                for(int end:{n-1,n-2}){
                    for(int j=end;j>=1;j-=2){
                        int u=(x[j-1]+a*x[j])%82,v=(x[j]+b*u)%82;
                        y[j]=(v+656-d*u)%82;
                        y[j-1]=(u+656-c*y[j])%82;
                    }
                    for(int m=0;m<2;m++){
                        int start=1-end%2;
                        delta[end-2]=0;
                        for(int j=end-3;j>=start;j--){
                            int val=model[m].value(y[j],y[j+1],y[j+2],y[j+3]);
                            delta[j]=delta[j+1]+(val?val:-20723266)-(T[j]-T[j+1]);
                        }
                        for(int len=4;len<=134;len+=2){
                            I top=g[m][len];
                            for(int last=end;last>=len-1;last-=2)
                                top=max(top,delta[last-len+1]-delta[last-2]);
                            g[m][len]=top;
                        }
                    }
                }
            }
            for(int m=0;m<2;m++){
                Vec totals{};
                auto gap=[&](int count){return loss[l][count]+highs[m][count];};
                for(int n:lengths){
                    I best=low;
                    for(int cut=n-1;cut>=1;cut--){
                        int x=cut-1-(cut%2==0);
                        int y=n-cut-(cut%2==0)-(n%2==0);
                        int miss=n-3-max(0,x-3)-max(0,y-3);
                        I relaxed=g[m][x]+g[m][y]+miss*worst;
                        best=max(best,relaxed);
                        if(cut==24||cut==25)totals[cut==24?2:4]+=relaxed;
                        if(cut==25)totals[6]+=g[m][y]+(n-3-max(0,y-3))*worst;
                        if(cut%2 && cut<=97){
                            int last=n%2==0;
                            I extra=y>=4?gap(cut)+gap(last):gap(n-3);
                            totals[cut]+=g[m][y]+extra;
                        }
                    }
                    totals[0]+=best;
                }
                for(int i=0;i<=97;i++)if(totals[i]>overall[i]){
                    overall[i]=totals[i]; winners[i]={a,b,c,d,m};
                }
            }
        }
        for(int i=0;i<=97;i++){
            cout<<overall[i];
            for(int q:winners[i])cout<<" "<<q;
            cout<<"\n";
        }
        cout<<flush;
    }
}
