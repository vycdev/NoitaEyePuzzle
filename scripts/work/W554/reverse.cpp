// Verify impossibility one beyond each bound. Group by unclocked stream.
#include <algorithm>
#include <array>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
#include <cassert>
using namespace std;
struct Segment { int start,tag; };
const int sizes[]={98,102,117,101,136,123,118,119,113};
bool reverse_check(vector<Segment>& spans,int k){
    int seen=0;
    for(auto e:spans) seen|=1<<e.tag;
    if(__builtin_popcount(seen)<k) return false;
    sort(spans.begin(),spans.end(),[](Segment a,Segment b){return a.start>b.start;});
    array<int,512> latest;
    latest.fill(-1);latest[0]=1000000000;
    vector<int> reached={0};
    for(auto e:spans){
        int bit=1<<e.tag;
        for(int i=int(reached.size())-1;i>=0;i--){
            int m=reached[i];
            if(!(m&bit)&&latest[m]>=e.start+sizes[e.tag]&&latest[m|bit]<0){
                latest[m|bit]=e.start;
                reached.push_back(m|bit);
                if(__builtin_popcount(m|bit)==k) return true;
            }
        }
    }
    return false;
}
int main(){
    int count;
    while(cin>>count){
        int limit[3],top=0;
        for(int& n:limit){cin>>n;top=max(n,top);}
        vector<vector<int>> verses(count);
        bool head[29]={};
        for(auto& v:verses){
            int n;cin>>n;v.resize(n);
            for(auto& x:v) cin>>x;
            for(int i=135;i<n;i++) head[v[i-135]]=true;
        }
        for(int step=32;step;step--){
            unordered_map<string,vector<Segment>> groups[3];
            int pos=0,num=0;
            for(auto& v:verses){
                for(int start=0;start<int(v.size());start++) if(head[v[start]]){
                    for(int j=8;j>=0;j--){
                        int len=sizes[j];
                        if(start+len>int(v.size())) continue;
                        ++num;
                        int next[136],prev[136];
                        for(int i=1;i<len;i++){next[i]=i+1;prev[i]=i-1;}
                        next[len-1]=1;prev[1]=len-1;
                        int cur=1,z=66,shift=0;
                        string code(1,char(v[start]));
                        for(int t=1;t<top;t++){
                            for(int r=(step+z-1)%(len-t);r;r--) cur=next[cur];
                            int letter=v[start+cur];
                            code.push_back(char(letter));
                            shift=(shift+17)%82;
                            int y=(letter+shift)%82;
                            z=y<z?y:y+1;
                            next[prev[cur]]=next[cur];
                            prev[next[cur]]=prev[cur];
                            cur=next[cur];
                            for(int a=0;a<3;a++) if(t+1==limit[a])
                                groups[a][code].push_back({pos+start,j});
                        }
                    }
                }
                pos+=int(v.size())+1;
            }
            cout<<num;
            int k=2;
            for(auto& g:groups){
                int feasible=0;
                for(auto& h:g) if(int(h.second.size())>=k && reverse_check(h.second,k)) feasible++;
                cout<<" "<<feasible;
                k=k==2?3:9;
            }
            cout<<"\n";
        }
        cout<<flush;
    }
}
