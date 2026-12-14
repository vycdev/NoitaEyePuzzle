#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
using namespace std;
using Order=array<int,10>;
using Cost=array<int,3>;
using M=unsigned __int128;
int wire[9][135],n[9],rep[10],rem[10],used[9];
Cost anywhere,last_only,indep;
long long visits;
int pop(M m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
void lower(Cost& a,const Cost& b){
    for(int k=0;k<3;k++)a[k]=min(a[k],b[k]);
}
struct Scores {
    int a=0,b=0,worst=0,second=0,da=0,db=0;
    void put(int p,int q,int r){
        a+=p;b+=q;da=max(da,p);db=max(db,q);
        if(r>worst)second=worst,worst=r;
        else second=max(second,r);
    }
    Cost bound(){return {a-da,b-db,second};}
};
void primary(Order o){
    int f[14][83]={},v[10][9][14]={},num[14]={},hist[14][91]={};
    for(int i=0;i<9;i++){
        int pos=0;
        for(int j=0;j<10;j++)
            for(int t=o[j],d=0;t<n[i];t+=10,d++){
                int x=wire[i][pos++];
                v[j][i][d]=x+1;
                f[d][x]++;
            }
        assert(pos==n[i]);
    }
    Scores free;
    for(int d=0;d<14;d++){
        for(int x:f[d])if(x){hist[d][x]++;num[d]++;}
        int r=max(0,num[d]-9);
        free.put(max(0,r-30),max(0,r-45),r);
    }
    lower(indep,free.bound());
    for(int j=0;j<10;j++){
        Scores sc;
        for(int d=0;d<14;d++){
            int r=num[d];
            auto h=hist[d];
            for(int i=0;i<9;i++)if(int x=v[j][i][d]){
                int& z=f[d][x-1];
                h[z]--; if(--z==0)r--;else h[z]++;
            }
            int a=0,b=0;
            for(int k=1,left=r-30;left>0;k++){
                a+=min(left,h[k])*k;
                b+=min(max(0,left-15),h[k])*k;
                left-=h[k];
            }
            sc.put(a,b,r);
            for(int i=0;i<9;i++)if(int x=v[j][i][d]){
                int& z=f[d][x-1];
                if(z)h[z]--;
                h[++z]++;
            }
        }
        lower(anywhere,sc.bound());
        if(o[j]==rep[9])lower(last_only,sc.bound());
        visits++;
    }
}
// Independent traversal places the wall explicitly as its own class, or
// tags a non-wall profile. Incrementally maintain rank multiplicity layers.
M layers[14][90];
int count_[14][83],distinct_[14],full[14][83],support_[14];
void walk(int left,int wall,bool picked){
    if(left==0){
        assert(picked);
        int cost[14][3]={},lo[14][3]={};
        for(int d=0;d<14;d++){
            int r=distinct_[d];
            int a=r-30,b=r-45;
            cost[d][2]=r;
            for(int k=0;a>0;k++){
                cost[d][0]+=a;cost[d][1]+=max(b,0);
                b=pop(layers[d][k+1])-45;
                a=b+15;
            }
            int s=max(0,support_[d]-9);
            lo[d][0]=max(0,s-30);lo[d][1]=max(0,s-45);lo[d][2]=s;
        }
        for(int skip=0;skip<14;skip++){
            Cost a={},b={};
            for(int d=0;d<14;d++)if(d!=skip){
                for(int k=0;k<2;k++)a[k]+=cost[d][k],b[k]+=lo[d][k];
                a[2]=max(a[2],cost[d][2]);b[2]=max(b[2],lo[d][2]);
            }
            lower(anywhere,a);lower(indep,b);
            if(wall==rep[9])lower(last_only,a);
        }
        visits++;
        return;
    }
    for(int j=0;j<=10;j++){
        bool drop=j==10;
        if(drop?picked:!rem[j])continue;
        int col=drop?wall:j;
        if(!drop)rem[j]--;
        for(int i=0;i<9;i++){
            int h=n[i]/10+(col<n[i]%10);
            for(int d=0;d<h;d++){
                int x=wire[i][used[i]++];
                if(!full[d][x]++)support_[d]++;
                if(!drop){
                    int z=count_[d][x]++;
                    if(!z)distinct_[d]++;
                    layers[d][z]|=M(1)<<x;
                }
            }
        }
        walk(left-1,wall,picked||drop);
        for(int i=0;i<9;i++){
            int h=n[i]/10+(col<n[i]%10);
            for(int d=h-1;d>=0;d--){
                int x=wire[i][--used[i]];
                if(!--full[d][x])support_[d]--;
                if(!drop){
                    int z=--count_[d][x];
                    if(!z)distinct_[d]--;
                    layers[d][z]^=M(1)<<x;
                }
            }
        }
        if(!drop)rem[j]++;
    }
}
void reset(){
    anywhere.fill(9999);last_only=indep=anywhere;visits=0;
}
int main(){
    for(int p=0;p<2;p++){
        for(int i=0;i<9;i++){
            cin>>n[i];for(int t=0;t<n[i];t++)cin>>wire[i][t];
        }
        Order o;
        fill_n(rem,10,0);
        for(int j=0;j<10;j++){
            rep[j]=j;
            for(int k=0;k<j;k++){
                bool same=true;
                for(int i=0;i<9;i++)same&=((n[i]+9-k)/10==(n[i]+9-j)/10);
                if(same){rep[j]=k;break;}
            }
            o[j]=rep[j];rem[o[j]]++;
        }
        reset();
        do{primary(o);}while(next_permutation(o.begin(),o.end()));
        auto x=anywhere,y=last_only,z=indep;
        long long v=visits;
        reset();
        for(int j=0;j<10;j++)if(rem[j]){
            rem[j]--;walk(10,j,false);rem[j]++;
        }
        assert(x==anywhere&&y==last_only&&z==indep&&v==visits);
        for(auto c:{x,y,z})for(int a:c)cout<<a<<" ";
        cout<<visits<<endl;
    }
}
