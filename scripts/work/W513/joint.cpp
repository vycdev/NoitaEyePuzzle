// Simultaneous chart and schedule relaxation. No chart or key selected.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Bits = unsigned __int128;
const Bits ALL=(Bits(1)<<83)-1;
int population(Bits x){
    return __builtin_popcountll(x)+__builtin_popcountll(x>>64);
}
Bits bit(int i){return Bits(1)<<i;}
Bits rotate83(Bits x,int k){return ((x<<k)&ALL)|(x>>(83-k));}
using Cost=array<array<int,83>,83>;
int hall(const Cost &m){
    int total=0;
    for(int j=0;;j++){
        Bits masks[83]={},unionAll=0;
        bool complete=true;
        for(int x=0;x<83;x++) for(int y=0;y<83;y++){
            if(m[x][y]<=j) masks[y]|=bit(x);
            else complete=false;
        }
        if(complete) break;
        int loss=0;
        for(auto mask:masks) loss+=!mask;
        for(int s=0;s<83;s++){
            Bits seen=0;
            for(int i=0;i<83;i++){
                seen|=masks[(s+i)%83];
                int n=population(seen);
                if(n+loss>=83) break;
                loss=max(loss,i+1-n);
            }
        }
        total+=loss;
    }
    return total;
}

int hall2(const Cost &m){
    int total=0;
    int peak=0;
    for(auto &row:m) peak=max(peak,*max_element(row.begin(),row.end()));
    for(int level=0;level<peak;level++){
        int next[83],loss=0;
        for(int x=0;x<83;x++){
            next[x]=83;
            for(int y=0;y<83;y++) if(m[x][y]<=level) next[x]=82-y;
        }
        for(int end=0;end<83;end++){
            int hist[84]={};
            for(int x=0;x<83;x++){
                next[x]=m[x][end]<=level?0:min(83,next[x]+1);
                hist[next[x]]++;
            }
            if(!hist[0]) loss++;
        }
        for(int end=0;end<83;end++){
            int hist[84]={};
            for(int x=0;x<83;x++){
                next[x]=m[x][end]<=level?0:min(83,next[x]+1);
                hist[next[x]]++;
            }
            int deficiency=0;
            for(int i=0;i<83;i++){
                deficiency+=1-hist[i];
                loss=max(loss,deficiency);
            }
        }
        total+=loss;
    }
    return total;
}

// Direct min-plus correlation and independently rotated threshold masks.
int pairBound(const Cost &a,const Cost &b){
    int losses[83]={};
    for(int x=0;x<83;x++){
        int direct[83],doubled[166];
        fill(direct,direct+83,1000);
        for(int y=0;y<166;y++) doubled[y]=b[x][y%83];
        for(int y=0;y<83;y++) for(int k=0;k<83;k++)
            direct[k]=min(direct[k],a[x][y]+doubled[y+k]);
        int ma=*max_element(a[x].begin(),a[x].end());
        int mb=*max_element(b[x].begin(),b[x].end());
        vector<Bits> left(ma+1),right(mb+1);
        for(int y=0;y<83;y++){
            left[a[x][y]]|=bit(y);
            right[b[x][y]]|=bit(y);
        }
        for(int k=0;k<83;k++){
            int ans=ma+mb;
            for(int i=0;i<=ma && i<ans;i++){
                Bits shifted=rotate83(left[i],k);
                for(int j=0;j<=mb && i+j<ans;j++)
                    if(shifted&right[j]) ans=i+j;
            }
            assert(direct[k]==ans);
            losses[k]+=ans;
        }
    }
    return *min_element(losses,losses+83);
}

int edges[6][6];
int partition(int set){
    if(!set) return 0;
    int i=__builtin_ctz(set),result=0;
    for(int j=i+1;j<6;j++) if(set&(1<<j))
        result=max(result,edges[i][j]+partition(set^(1<<i)^(1<<j)));
    return result;
}

int main(){
    int packets;
    cin>>packets;
    while(packets--){
        int ok[83],d0,d1,f0,f1;
        for(int &v:ok) cin>>v;
        cin>>d0>>d1>>f0>>f1;
        vector<vector<int>> rows(9);
        for(auto &c:rows){
            int n; cin>>n;
            c.resize(n);
            for(auto &x:c) cin>>x;
        }
        assert(cin);
        for(int f=f0;f<=f1;f++) for(int d=d0;d<=d1;d++){
            Cost cost[6]={},audit[6]={};
            for(auto &row:rows){
                for(int t=0;t<(int)row.size();t++){
                    int h=(d*(t/6)+(t?row[t-1]*f:0))%83;
                    for(int y=0;y<83;y++) cost[t%6][row[t]][y]+=1-ok[(y+83-h)%83];
                }
                for(int r=0;r<6;r++){
                    int s=0;
                    for(int t=r;t<(int)row.size();t+=6){
                        for(int p=0;p<83;p++) if(!ok[p])
                            audit[r][row[t]][(p+s+(t&&f?row[t-1]:0))%83]++;
                        s+=d;
                    }
                }
            }
            for(int i=0;i<6;i++){
                assert(cost[i]==audit[i]);
                int h=hall(cost[i]);
                assert(h==hall2(audit[i]));
                cout<<h<<' ';
                for(int j=i+1;j<6;j++) edges[i][j]=pairBound(cost[i],cost[j]);
            }
            int bound=partition(63);
            int order[]={0,1,2,3,4,5}, best=0;
            do{
                int z=0;
                for(int i=0;i<6;i+=2)
                    z+=edges[min(order[i],order[i+1])][max(order[i],order[i+1])];
                best=max(best,z);
            }while(next_permutation(order,order+6));
            assert(best==bound);
            cout<<bound<<'\n';
        }
    }
}
