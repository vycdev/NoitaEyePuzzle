// Verify error bounds independently. Build histograms with repeated-column
// contributions and use an order-statistic threshold for the three sizes.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <string>
#include <iostream>
using namespace std;
using H=array<int,83>;
int n[9],y[9][140];
int key[]={9,10,16,23,24,25};
using Score=array<int,3>;
void score(H f, Score& best){
    int prev=0,sum=0;
    for(int i=0;i<3;i++){
        int next=27+11*i+(i==2?4:0); // 27,38,53 smallest
        nth_element(f.begin()+prev,f.begin()+next,f.end());
        for(int j=prev;j<next;j++)sum+=f[j];
        best[2-i]=min(best[2-i],sum);
        prev=next;
    }
}
void check(Score best){
    for(int b:best){
        int c;cin>>c;
        assert(cin&&b==c);
    }
}
int main(){
    for(int j=0;j<9;j++){
        cin>>n[j];assert(n[j]<140);
        for(int i=0;i<n[j];i++)cin>>y[j][i];
    }
    // Position groups for each assignment of wire slot t to original slot s.
    static H cells[27][26][26][48];
    for(int j=0;j<9;j++)for(int t=0;t<n[j];t++){
        int a=t-t%26,m=min(n[j]-a,26);
        for(int s=0;s<m;s++)for(int h=0;h<48;h++){
            int u=(h%24<12?s:t%26)+(h%12<6?a:0);
            int x=(y[j][t]+83+(h<24?-1:1)*key[(u+h)%6])%83;
            cells[m][t%26][s][h][x]++;
        }
    }
    // Derive the actual list, including any repeated sizes just once.
    bool seen[27]={};
    seen[26]=true;
    for(int j=0;j<9;j++)seen[n[j]%26]=true;
    Score minima[48];
    for(auto& q:minima)q.fill(2000);
    array<int,6> priority={0,1,2,3,4,5};
    do{
        for(int r=0;r<8;r++){
            H freq[48]={};
            for(int m=1;m<=26;m++)if(seen[m]){
                array<int,26> pos;
                for(int s=0;s<m;s++)pos[s]=s;
                auto rank=[&](int s){
                    int j=lower_bound(key,key+6,s)-key;
                    int dir=(j==0?r%2:j==2?r/2%2:r/4);
                    return priority[j]*100+(dir?-s:s);
                };
                sort(pos.begin(),pos.begin()+m,[&](int i,int j){return rank(i)<rank(j);});
                for(int t=0;t<m;t++)for(int h=0;h<48;h++)
                    for(int i=0;i<83;i++)freq[h][i]+=cells[m][t][pos[t]][h][i];
            }
            for(int h=0;h<48;h++)score(freq[h],minima[h]);
        }
    }while(next_permutation(priority.begin(),priority.end()));
    for(auto v:minima)check(v);
    puts("piece costs pass");fflush(stdout);
    for(int j=0;j<82;j++){
        string perm;int sign;
        cin>>perm>>sign;assert(perm.size()==6);
        H c[26][6]={};
        for(int t=0;t<26;t++)for(int i=0;i<6;i++)for(int x=0;x<83;x++){
            int q=i;
            for(int b=1;b<=5;b++){
                int v=(x+83+sign*key[q])%83;
                for(int l=0;l<9;l++)if(n[l]>=26*b&&y[l][26*(b-1)+t]==v)c[t][i][x]++;
                q=perm[q]-'0';
            }
        }
        for(int stride:{1,5})for(int a=0;a<26;a++){
            Score low={2000,2000,2000};
            for(int z=0;z<7776;z++){
                H freq={};
                int code=z;
                for(int k=0;k<5;k++,code/=6){
                    const auto& col=c[(a+stride*k)%26][code%6];
                    for(int x=0;x<83;x++)freq[x]+=col[x];
                }
                score(freq,low);
            }
            check(low);
        }
    }
    puts("all grouped costs pass");
}
