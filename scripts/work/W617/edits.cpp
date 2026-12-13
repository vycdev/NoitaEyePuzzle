#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <queue>
#include <string>
#include <vector>
using namespace std;
using B=__uint128_t;
using Row=vector<int>;
using Matrix=vector<Row>;
struct Form{int p,s,c;};

int main(){
    int n,m,k;
    char f;
    string d;
    while(cin>>n>>m>>k>>f>>d){
        Row seed(7),y(n),allowed(m);
        for(auto& x:seed)cin>>x;
        for(auto& b:y)cin>>b;
        for(int i=0;i<k;i++){int x;cin>>x;allowed[x]=1;}
        B choices[3][83]{};
        for(int s=-1;s<=1;s++)for(int c=0;c<m;c++)for(int a=0;a<m;a++)
            if(allowed[(m+c+s*a)%m])choices[s+1][c]|=B(1)<<a;
        Matrix span(n+1,Row(4));
        int literal=0;
        for(int i=0;i<n;i++)for(int h=0;h<4;h++){
            B domains[7];
            Form q[7];
            for(int j=0;j<7;j++){
                domains[j]=(B(1)<<m)-1;
                q[j]={j,1,0};
            }
            for(int l=0;i+l<n;l++){
                int pos=(l+d[(h+l)%4]-'1')%7;
                auto [p,s,c]=q[pos];
                int x=(y[i+l]+m-c)%m;
                domains[p]&=choices[1-s][x];
                if(!domains[p])break;
                if(i==0&&h==0&&literal==l&&allowed[(x+m-s*seed[p])%m])literal++;
                q[l%7]=f=='x'?Form{p,-s,x}:Form{0,0,y[i+l]};
                span[i][h]++;
            }
            // Independent branch-specific recurrence by ancestor summation.
            array<array<bool,83>,7> bad{};
            int L=0;
            for(;i+L<n;L++){
                int j=L,c=0,s=1;
                do {
                    c+=s*y[i+j];s=-s;
                    j-=8-(d[(h+j)%4]-'0');
                }while(j>=0&&f=='x');
                if(j>=0){if(!allowed[(m+c-y[i+j])%m])break;}
                else{
                    bool ok=false;
                    for(int a=0;a<m;a++){
                        if(!allowed[(m*m*200+c+s*a)%m])bad[j+7][a]=true;
                        ok|=!bad[j+7][a];
                    }
                    if(!ok)break;
                }
            }
            assert(L==span[i][h]);
        }
        // Independent check of the literal prefix.
        auto queue0=seed;
        int first=0;
        for(int i=0;i<n;i++){
            int x=(m+y[i]-queue0[d[i%4]-'1'])%m;
            if(!allowed[x])break;
            first++;
            queue0.erase(queue0.begin());queue0.push_back(f=='x'?x:y[i]);
        }
        assert(first==literal);
        Matrix dp(n+1,Row(4));
        int longest=0;
        auto after=[&](int i,int h,int limit,bool initial){
            int best=n+1;
            for(int l=0;l<=limit;l++){
                int j=i+l,u=(h+l)%4;
                if(j==n){best=0;if(!initial)longest=max(longest,l+1);break;}
                int v=(u+1)%4;
                best=min(best,1+min(dp[j+1][u],dp[j+1][v]));
                if(l||initial)best=min(best,1+dp[j][v]);
                if(!initial)longest=max({longest,l+1+span[j][v],
                    l+1+span[j+1][v],l+span[j+1][u],limit});
            }
            return best;
        };
        for(int i=n-1;i>=0;i--){
            for(int h=0;h<4;h++)dp[i][h]=after(i,h,span[i][h],false);
            Row base=dp[i];
            for(int h=0;h<4;h++)for(int z=1;z<=3;z++)
                dp[i][h]=min(dp[i][h],z+base[(h+z)%4]);
        }
        int cost=after(0,0,literal,true);
        // Forward BFS. A state is a new free segment following a charged edit.
        Matrix distance(n+1,Row(4,n+2));
        queue<pair<int,int>> q;
        q.emplace(-1,0);
        int check=n;
        while(!q.empty()){
            auto [i,h]=q.front();q.pop();
            int lim=i<0?literal:span[i][h],dist=i<0?0:distance[i][h];
            i=max(i,0);
            if(dist>=check)continue;
            if(i+lim==n){check=min(check,dist);continue;}
            for(int j=i;j<=i+lim;j++){
                for(auto [di,dh]:{pair{1,1},pair{1,0},pair{0,1}}){
                    int u=j+di,v=(h+j-i+dh)%4;
                    if(distance[u][v]>dist+1){
                        distance[u][v]=dist+1;
                        q.emplace(u,v);
                    }
                }
            }
        }
        assert(check==cost);
        cout<<cost<<" "<<max(longest,n==0?0:span[0][0])<<"\n";
    }
}
