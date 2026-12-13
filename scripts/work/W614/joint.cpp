#include <cassert>
#include <iostream>
#include <algorithm>
#include <array>
#include <vector>
#include <ctime>
using namespace std;
struct Candidate{
    int a,b,h,k;
    vector<int> starts;
};
struct Band{
    vector<int> positions[29],sizes[29];
    vector<Candidate> ties;
    int k=0;
    long long hist[98]={};
    void clear(){
        for(int h=0;h<29;h++){positions[h].clear();sizes[h].clear();}
    }
    void add(int h,int s,int n){
        hist[n]++;
        if(n>=k){positions[h].push_back(s);sizes[h].push_back(n);}
    }
    void close(int a,int b){
        for(int h=0;h<29;h++){
            if(positions[h].size()<9)continue;
            int last[98];int number[98]={};
            fill(last,last+98,-100);
            int best=-1;
            for(int i=0;i<positions[h].size();i++){
                int s=positions[h][i];
                for(int l=k;l<=sizes[h][i];l++)if(s>=last[l]+98){
                    last[l]=s;
                    if(++number[l]>=9)best=max(best,l);
                }
            }
            // Independently cover all intervals at the first infeasible
            // length by points, from the opposite end of the runo.
            int at=max(k,best+1),point=1000000000,used=0;
            for(int i=int(positions[h].size())-1;i>=0;i--)if(sizes[h][i]>=at){
                int s=positions[h][i];
                if(s+98<=point){point=s;used++;}
                assert(s<=point && point<s+98);
            }
            assert(used<9);
            if(best<k)continue;
            if(best>k){ties.clear();k=best;}
            Candidate c{a,b,h,k,{}};
            for(int i=0;i<positions[h].size();i++)if(sizes[h][i]>=k)c.starts.push_back(positions[h][i]);
            ties.push_back(c);
        }
    }
    void dump(){
        for(auto x:hist)cout<<x<<" ";
        cout<<'\n'<<k<<" "<<ties.size()<<"\n";
        for(auto &c:ties){
            cout<<c.a<<" "<<c.b<<" "<<c.h;
            for(auto s:c.starts)cout<<" "<<s;
            cout<<"\n";
        }
    }
};
int enc[64][29][29],inv[64][29][82];
int main(){
    for(int k=0;k<64;k++)for(int p=0;p<29;p++){
        int i=((k/8+1)*p+k%8)%40;
        for(int x=0;x<82;x++){
            int z=(2*i+1+2*(i>=20))*x%82;
            inv[k][p][z]=x;
            if(x<29)enc[k][p][x]=z;
        }
    }
    for(int l=0;l<4;l++){
        vector<int> v[26];
        int m;cin>>m;
        while(m--){
            int r,n;cin>>r>>n;assert(n<999000);
            v[r].resize(n);
            for(auto& x:v[r])cin>>x;
        }
        Band equal,valid;
        for(int a=0;a<64;a++)for(int b=0;b<64;b++)if(a!=b){
            equal.clear();valid.clear();
            for(int r=17;r<=25;r++)
                for(int s=0;s+98<=v[r].size();s++){
                    int* x=&v[r][s];
                    int p=0,q=0,t=1,z=97;
                    for(;t<=97;t++){
                        q=inv[b][q][enc[a][p][x[t]]];p=x[t];
                        if(p!=q && z==97)z=t-1;
                        if(q>=29)break;
                    }
                    equal.add(x[0],r*1000000+s,z);
                    valid.add(x[0],r*1000000+s,t-1);
                }
            equal.close(a,b);valid.close(a,b);
        }
        equal.dump();valid.dump();
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
