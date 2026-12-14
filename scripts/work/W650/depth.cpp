// Read packets from stdin. Calculate only lower bounds, never a decoding.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
using namespace std;
using Order=array<int,10>;
using Cost=array<int,6>;
int n[9],c[9][135],h[9][10];
Cost optimistic,reverse_min;
int count1,count2;
Cost sort_cost(const Order& o){
    int freq[14][83]={};
    for(int i=0;i<9;i++){
        int t=0;
        for(int j:o)
            for(int y=0;y<h[i][j];y++) freq[y][c[i][t++]]++;
        assert(t==n[i]);
    }
    Cost ans={};
    for(int d=0;d<14;d++){
        auto &f=freq[d];
        sort(f,f+83);
        int a=accumulate(f,f+53,0),b=accumulate(f,f+38,0);
        int m=83-(upper_bound(f,f+83,0)-f);
        ans[0]+=a; ans[1]+=b; ans[2]=max(ans[2],m);
        if(d==8) copy_n(ans.begin(),3,ans.begin()+3);
    }
    return ans;
}
int freq[14][83],hist[14][91],distinct_[14],rem[10],suffix_len[9];
void walk(int left){
    if(left==0){
        count2++;
        Cost x={};
        for(int d=0;d<14;d++){
            int a=distinct_[d]-30,b=a-15;
            for(int k=1;a>0;k++){
                x[0]+=k*min(a,hist[d][k]); a-=hist[d][k];
                if(b>0){x[1]+=k*min(b,hist[d][k]); b-=hist[d][k];}
            }
            x[2]=max(x[2],distinct_[d]);
            if(d==8)copy_n(x.begin(),3,x.begin()+3);
        }
        for(int k=0;k<6;k++) reverse_min[k]=min(reverse_min[k],x[k]);
        return;
    }
    for(int j=0;j<10;j++) if(rem[j]){
        rem[j]--;
        for(int i=0;i<9;i++){
            int end=n[i]-suffix_len[i];
            suffix_len[i]+=n[i]/10+(n[i]%10>j);
            for(int t=n[i]-suffix_len[i],d=0;t<end;t++,d++){
                int& z=freq[d][c[i][t]];
                if(z==0)distinct_[d]++; else hist[d][z]--;
                hist[d][++z]++;
            }
        }
        walk(left-1);
        for(int i=0;i<9;i++){
            int begin=n[i]-suffix_len[i];
            suffix_len[i]-=n[i]/10+(n[i]%10>j);
            for(int t=begin,d=0;t<n[i]-suffix_len[i];t++,d++){
                int& z=freq[d][c[i][t]];
                hist[d][z]--;
                if(--z==0) distinct_[d]--; else hist[d][z]++;
            }
        }
        rem[j]++;
    }
}
void print(Cost x){for(int k:x) cout<<k<<" ";}
int main(){
    Order id;
    for(int& j:id)cin>>j;
    int packets;cin>>packets;
    while(packets--){
        for(int i=0;i<9;i++){
            cin>>n[i]; assert(n[i]<=135);
            for(int t=0;t<n[i];t++){cin>>c[i][t]; assert(0<=c[i][t]&&c[i][t]<83);}
            for(int j=0;j<10;j++){
                h[i][j]=0;
                for(int t=j;t<n[i];t+=10)h[i][j]++;
            }
        }
        Order o;
        iota(o.begin(),o.end(),0);
        print(sort_cost(o)); print(sort_cost(id));
        fill_n(rem,10,0);
        for(int j=0;j<10;j++){
            for(int k=0;k<j;k++){
                bool same=true;
                for(int i=0;i<9;i++)same&=h[i][j]==h[i][k];
                if(same){o[j]=k;break;}
            }
            rem[o[j]]++;
        }
        optimistic.fill(2000); reverse_min.fill(2000);count1=count2=0;
        do{
            auto x=sort_cost(o);
            for(int j=0;j<6;j++) optimistic[j]=min(optimistic[j],x[j]);
            count1++;
        }while(next_permutation(o.begin(),o.end()));
        walk(10);
        assert(optimistic==reverse_min&&count1==count2);
        print(optimistic); cout<<count1<<endl;
    }
}
