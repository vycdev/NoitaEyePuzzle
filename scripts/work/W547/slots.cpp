// Capacity replay: every cell in one rank group must draw the same type.
#include <vector>
#include <algorithm>
#include <cassert>
#include <iostream>
using namespace std;
using V=vector<int>;
using Rows=vector<V>;
bool search(Rows &lines,const Rows& need,int k){
    if(k==int(need.size()))return true;
    const V& group=need[k];
    int row=group.front();
    for(int idx=0;idx<int(lines[row].size());idx++){
        int word=lines[row][idx];
        if(word<0 || find(lines[row].begin(),lines[row].begin()+idx,word)!=lines[row].begin()+idx)continue;
        V used;
        for(int i:group){
            auto it=find(lines[i].begin(),lines[i].end(),word);
            if(it==lines[i].end())break;
            used.push_back(it-lines[i].begin());*it=-1;
        }
        bool found=used.size()==group.size()&&search(lines,need,k+1);
        for(int j=0;j<int(used.size());j++)lines[group[j]][used[j]]=word;
        if(found)return true;
    }
    return false;
}
int run(Rows& lines,const V& ids,const Rows& groups,int start){
    Rows need;
    for(auto& positions:groups){
        V req;
        for(int t:positions)req.push_back(ids[start+t]);
        sort(req.begin(),req.end(),[&](int a,int b){return lines[a].size()<lines[b].size();});
        if(!search(lines,{req},0))return 0;
        need.push_back(req);
    }
    // Fail first on groups with few possible edge types.
    auto weight=[&](const V& q){
        int n=0;
        for(int word:lines[q[0]]){
            if(all_of(q.begin(),q.end(),[&](int i){
                return count(lines[i].begin(),lines[i].end(),word)>=count(q.begin(),q.end(),i);
            }))n++;
        }
        return n;
    };
    stable_sort(need.begin(),need.end(),[&](const V& a,const V& b){return weight(a)<weight(b);});
    return 1+search(lines,need,0);
}
int main(){
    int m;cin>>m;
    V widths(m);
    vector<Rows> groups(m);
    for(int j=0;j<m;j++){
        int a,b,c,k;cin>>a>>b>>c>>k;
        widths[j]=a+b+c;
        while(k--){
            int size;cin>>size;V pos(size);
            for(auto& v:pos)cin>>v;
            groups[j].push_back(pos);
        }
    }
    for(int setting=0;setting<4;setting++){
        Rows stats(m,V(4));
        for(int r=0;r<50;r++){
            int n;cin>>n;V sizes(n),ids;
            for(int j=0;j<n;j++){cin>>sizes[j];ids.insert(ids.end(),sizes[j],j);}
            Rows one(n),two(n);
            for(Rows* pp:{&one,&two})for(int j=0;j<n;j++){
                (*pp)[j].resize(sizes[j]);
                for(int& v:(*pp)[j])cin>>v;
            }
            assert(cin);
            for(int w=0;w<m;w++)for(int s=0;s+widths[w]<=int(ids.size());s++){
                int h=run(one,ids,groups[w],s);
                V& d=stats[w];d[0]++;d[1]+=h>0;d[2]+=h==2;
                if(h==2)d[3]+=run(two,ids,groups[w],s)==2;
                if(h==2)cerr<<setting<<" "<<r+1<<" "<<w<<" "<<s<<"\n";
            }
        }
        for(auto& row:stats)cout<<row[0]<<" "<<row[1]<<" "<<row[2]<<" "<<row[3]<<"\n";
    }
}
