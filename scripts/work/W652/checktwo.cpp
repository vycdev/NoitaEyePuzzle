// Simpler independent enumeration: check each possible first edit, then
// jump from a failed second edit to the next position where either of
// the two offending letters could change. No rectangle masks.
#include <iostream>
#include <vector>
#include <string>
#include <unordered_set>
#include <algorithm>
#include <cassert>
using namespace std;
struct Edge { int a,b; };
struct Event {int a,b,seg1,seg2;};
int main(){
    int n,nr; cin>>n>>nr;
    vector<int>x(n+1);for(int&u:x)cin>>u;
    vector<Edge> edges;
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)
        if((x[i]==x[j])+(x[i+1]==x[j+1])==1)edges.push_back({i,j});
    unordered_set<string> found;
    while(nr--){
        string source;cin>>source;
        int length=source.size();
        source="~~"+source+"~~";
        for(int start=0;start+n-2<=length;start++){
            const char*s=source.data()+2+start;
            for(int d=-1;d<=1;d++)for(int e=-1;e<=1;e++){
                if(start+n+d+e>length)continue;
                // All equal-character events for each pair of segments.
                // Conflicts in 00 and 22 give immediate limits.
                int offsets[]={0,d,d+e};
                int maxp=n-1,minq=0;
                Event events[2048];int count=0;
                for(auto [i,j]:edges){
                    if(s[i]==s[j])maxp=min(maxp,j);
                    if(s[i+d+e]==s[j+d+e])minq=max(minq,i+(e==1));
                    for(int u=0;u<2;u++)for(int v=1;v<3;v++){
                        if(s[i+offsets[u]]==s[j+offsets[v]])events[count++]={i,j,u,v};
                    }
                }
                // Place second edit q. A collision survives moving p until
                // the segment containing one of its endpoints changes.
                for(int q=n-1;q>=minq;q--){
                    int p=0,limit=min(maxp,q-(d!=1));
                    while(p<=limit){
                        int jump=p;
                        for(int k=0;k<count;k++){
                            auto [i,j,u,v]=events[k];
                            if((i==q||j==q)&&e!=1)continue;
                            if((i==p||j==p)&&d!=1)continue;
                            int a=(i>=p)+(i>=q),b=(j>=p)+(j>=q);
                            if(a!=u||b!=v)continue;
                            if(p<=i)jump=i+(d==1);
                            else if(p<=j)jump=j+(d==1);
                            else jump=limit+1;
                            assert(jump>p);
                            break;
                        }
                        if(jump==p){
                            string t;
                            for(int i=0;i<n;i++){
                                if((i==p&&d!=1)||(i==q&&e!=1))t+='?';
                                else t+=s[i+offsets[(i>=p)+(i>=q)]];
                            }
                            found.insert(t);p++;
                        }else p=jump;
                    }
                }
            }
        }
    }
    int old;cin>>old;
    while(old--){string s;cin>>s;found.erase(s);}
    cout<<found.size()<<"\n";
    for(auto &s:found)cout<<s<<"\n";
}
