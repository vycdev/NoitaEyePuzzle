// Compare the minimum unavoidable nonletter penalty by two directions of traversal.
#include <iostream>
#include <algorithm>
#include <vector>
#include <cassert>
#include <ctime>
using namespace std;
int send[64][82][82],undo[64][82][82];
int block(int* z,int len,int k){
    if(len<4)return 0;
    int opt=len;
    for(int y=0;y<82;y++){
        int v=y,seen=y>=29?0:-9,pen=0;
        for(int t=1;t<len;t++){
            v=undo[k][v][z[t]];
            if(v>=29)seen=t;
            if(t>=3)pen+=seen>t-4;
            if(pen>=opt)break;
        }
        opt=min(opt,pen);
        if(!opt)break;
    }
    // Reverse: distance to first illegal symbol in suffix, cost of later windows.
    int d[2][82],cost[2][82];
    for(int v=0;v<82;v++){d[(len-1)%2][v]=v>=29?0:4;cost[(len-1)%2][v]=0;}
    for(int t=len-2;t>=0;t--){
        int i=t%2;
        for(int v=0;v<82;v++){
            int y=undo[k][v][z[t+1]];
            d[i][v]=v>=29?0:d[1-i][y]+1;
            cost[i][v]=cost[1-i][y]+(t+4<=len && d[i][v]<4);
        }
    }
    assert(opt==*min_element(cost[0],cost[0]+82));
    return opt;
}
int main(){
    for(int k=0;k<64;k++)for(int p=0;p<82;p++){
        int i=((k/8+1)*p+k%8)%40;
        for(int x=0;x<82;x++){
            int z=(2*i+1+2*(i>=20))*x%82;
            send[k][p][x]=z;undo[k][p][z]=x;
        }
    }
    for(int c=0;c<4;c++){
        vector<int> text[9];
        for(auto& row:text){int n;cin>>n;row.resize(n);for(int& x:row)cin>>x;}
        for(int a=0;a<64;a++){
            vector<int> lines[9];
            for(int j=0;j<9;j++){
                int p=0;
                for(int x:text[j]){lines[j].push_back(send[a][p][x]);p=x;}
            }
            for(int b=0;b<64;b++)if(a!=b){
                int bounds[31]={};
                for(int size:{8,12,16,20,24,32}){
                    vector<int> scores;
                    int sum=0;
                    for(auto& row:lines)for(int s=0;s<row.size();s+=size){
                        int val=block(row.data()+s,min(size,int(row.size())-s),b);
                        scores.push_back(val);sum+=val;
                    }
                    sort(scores.rbegin(),scores.rend());
                    for(int t=0;t<=30;t++){
                        bounds[t]=max(bounds[t],sum);
                        if(t<scores.size())sum-=scores[t];
                    }
                }
                for(auto v:bounds)cout<<v<<" ";
                cout<<"\n";
            }
        }
        cout.flush();
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
