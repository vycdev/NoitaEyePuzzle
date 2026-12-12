// Count acceptable shifts by inverse translation. Hall intervals by row distances.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;

int main(){
    vector<vector<int>> packet(9);
    for(auto &row:packet){
        int n; cin>>n;
        row.resize(n);
        for(auto &c:row) cin>>c;
    }
    for(int arm=0;arm<6;arm++){
        for(int p: {30,45,56}){
            int valid[83]={};
            for(int j=0;j<30;j++) valid[j]=1;
            if(p>=45) for(int j=68;j<83;j++) valid[j]=1;
            if(p==56) for(char c:string(".,!?:;'\"-()")) valid[c-3]=1;
            int least[2][3]={{2000,2000,2000},{2000,2000,2000}};
            for(int mask=0;mask<512;mask++){
                if(mask!=511 && __builtin_popcount(mask)!=3) continue;
                int count[83]={}, hits[83][83]={}, cost[83][83];
                for(int i=0;i<9;i++) if(mask>>i&1){
                    auto &row=packet[i];
                    for(int t=0;t<(int)row.size();t++){
                        int x=row[t], offset;
                        int e[]={4,24,4}, k[]={10,13,14,22,4,17};
                        if(arm<2) offset=(t/3)*32+(t%3==0?4:t%3==1?28:32)+k[t%6];
                        else if(arm<4){
                            int prefix[]={10,23,37,59,63,80};
                            offset=(t/6)*80+prefix[t%6]+e[t%3];
                        }else offset="TREBLEEYEKNOWER"[t%15]-'A';
                        if(t && arm%2) offset+=row[t-1];
                        count[x]++;
                        for(int j=0;j<83;j++) if(valid[j]) hits[x][(offset+j)%83]++;
                    }
                }
                int lower=0,single=0,hall=0;
                for(int x=0;x<83;x++){
                    lower+=count[x]-*max_element(hits[x],hits[x]+83);
                    for(int y=0;y<83;y++) cost[x][y]=count[x]-hits[x][y];
                }
                for(int level=0;level<*max_element(count,count+83);level++){
                    int loss=0;
                    bool seen[83]={};
                    int nearest[83];
                    for(int x=0;x<83;x++){
                        nearest[x]=83;
                        for(int y=82;y>=0;y--) if(cost[x][y]<=level){
                            nearest[x]=y; seen[y]=true;
                        }
                        loss+=nearest[x]==83;
                    }
                    loss=max(loss,(int)std::count(seen,seen+83,false));
                    single+=loss;
                    // Scan backwards, update distances to first neighbor in cyclic interval.
                    for(int start=82;start>=0;start--){
                        int freq[84]={};
                        for(int x=0;x<83;x++){
                            nearest[x]=cost[x][start]<=level?0:min(83,nearest[x]+1);
                            freq[nearest[x]]++;
                        }
                        int delta=0;
                        for(int l=0;l<83;l++){
                            delta+=1-freq[l];
                            loss=max(loss,delta);
                        }
                    }
                    hall+=loss;
                }
                auto &out=least[mask!=511];
                out[0]=min(out[0],lower);
                out[1]=min(out[1],single);
                out[2]=min(out[2],hall);
            }
            for(auto &a:least) for(int v:a) cout<<v<<' ';
            cout<<'\n';
        }
    }
}
