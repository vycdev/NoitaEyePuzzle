#include <algorithm>
#include <array>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;

using Pair = array<int,2>;
static bool seen[31*31*31];
static int fold_shift[83][83];

Pair scalar(const vector<int> &seq,const vector<int> &key){
    int n=seq.size();
    int paircode=0,sum=0;
    int prefix[136]={};
    Pair best{};
    for(int t=0;t<n;t++){
        int z=fold_shift[seq[t]][key[t]];
        int tri=paircode*31+z;
        paircode=tri%(31*31);
        sum+=t>=2 && seen[tri];
        prefix[t+1]=sum;
        if(t>=23)best[0]=max(best[0],sum-prefix[t-21]);
        if(t>=39)best[1]=max(best[1],sum-prefix[t-37]);
    }
    return best;
}

// Alternative scan. Slide in ciphertext order along the walk, generate a
// phase-indexed hit vector per triple and keep only hit locations.
Pair sparse(const vector<int> &seq,const vector<vector<int>> &keys){
    int n=seq.size();
    Pair best{};
    int positions[168][136],length[168]={},left[168][2]={};
    for(int t=0;t+2<n;t++){
        auto a=fold_shift[seq[t]],b=fold_shift[seq[t+1]],c=fold_shift[seq[t+2]];
        for(int j=0;j<168;j++){
            auto &k=keys[j];
            if(!seen[961*a[k[t]]+31*b[k[t+1]]+c[k[t+2]]])continue;
            int *p=positions[j];
            p[length[j]++]=t;
            for(int w=0;w<2;w++){
                while(p[left[j][w]]<=t-(22+16*w))left[j][w]++;
                best[w]=max(best[w],length[j]-left[j][w]);
            }
        }
    }
    return best;
}

void overlaps(const vector<int> &seq,const vector<vector<int>> &keys,
              int d,int b,bool inverse){
    for(int j=0;j<168;j++){
        const auto &k=keys[j];
        int n=seq.size(),code=0,sum=0;
        int prefix[136]={};
        for(int t=0;t<n;t++){
            code=(code%961)*31+fold_shift[seq[t]][k[t]];
            sum+=t>=2 && seen[code];
            prefix[t+1]=sum;
            if(t>=23 && sum-prefix[t-21]>=17)
                cout<<d<<" "<<b<<" "<<inverse<<" "<<j<<" "<<t-23<<" "<<sum-prefix[t-21]<<"\n";
        }
    }
}

int main(){
    int count;
    cin>>count;
    while(count--){
        int x,y,z;
        cin>>x>>y>>z;
        seen[x*961+y*31+z]=true;
    }
    for(int i=0;i<83;i++){
        int val;
        cin>>val;
        for(int k=0;k<83;k++)fold_shift[(i+k)%83][k]=val;
    }
    vector<vector<int>> keys(168,vector<int>(135));
    for(auto &k:keys)for(int &x:k)cin>>x;
    int n,mode;
    while(cin>>mode>>n){
        vector<int> row(n),pos(n),rev(n),seq(n);
        for(int &x:row)cin>>x;
        if(mode>=0){
            int d;
            cin>>d;
            int size=n/gcd(d,n);
            for(int t=0;t<n;t++)seq[t]=row[(t/size+(t%size)*(d+n))%n];
            Pair result=scalar(seq,keys[mode]);
            cout<<result[0]<<" "<<result[1]<<endl;
            continue;
        }
        Pair overall{},second{};
        for(int d=0;d<n;d++){
            int size=n/gcd(d,n);
            for(int b=0;b<n;b++){
                for(int t=0;t<n;t++){
                    pos[t]=(t/size+(t%size)*d+b)%n;
                    rev[pos[t]]=t;
                }
                for(auto &route:{&pos,&rev}){
                    for(int t=0;t<n;t++)seq[t]=row[(*route)[t]];
                    if(mode==-2){
                        overlaps(seq,keys,d,b,route==&rev);
                        continue;
                    }
                    Pair local{};
                    for(auto &k:keys){
                        auto v=scalar(seq,k);
                        for(int i=0;i<2;i++)local[i]=max(local[i],v[i]);
                    }
                    Pair alt=sparse(seq,keys);
                    if(local!=alt)return 2;
                    for(int i=0;i<2;i++)overall[i]=max(overall[i],local[i]);
                }
            }
        }
        cout<<overall[0]<<" "<<overall[1]<<endl;
    }
}
