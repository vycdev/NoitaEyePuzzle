#include <algorithm>
#include <vector>
#include <string>
#include <cassert>
using namespace std;

struct Interval{int start,length,bag;};
struct Wire{
    int n;
    vector<vector<int>> pos;
    vector<vector<Interval>> candidates;
    vector<vector<int>> at;
    vector<int> length;
    Wire(int n,const unsigned char *z):n(n),candidates(n),at(n){
        vector<string> names;
        for(int i=0;i<n;i++){
            string key;
            for(int j=i;j<n;j++){
                key+=z[j];
                sort(key.begin(),key.end());
                int id=names.size();
                if(static_cast<int>(key.size())<=n/2){
                    for(int t=0;t<(int)names.size();t++)if(names[t]==key){id=t;break;}
                }
                if(id==(int)names.size()){
                    names.push_back(key);
                    pos.emplace_back();
                    length.push_back(key.size());
                }
                pos[id].push_back(i);
                at[i].push_back(id);
            }
        }
        for(int j=0;j<(int)pos.size();j++)
            if(pos[j].back()-pos[j].front()>=length[j])
                for(int x:pos[j])candidates[x].push_back({x,length[j],j});
        for(auto& v:candidates)reverse(v.begin(),v.end());
    }
};
static Wire *wire;
extern "C" void init_wire(int n,const unsigned char *z){
    delete wire;
    wire=new Wire(n,z);
}
struct Search{
    int threshold;
    int m,*tag;
    int freq[150]{},which[150],answer[150],bound[150];
    vector<bool> used;
    bool trim=false;
    long long nodes=0;
    bool exact(int i,int x){
        if(i==m)return trim || x==wire->n;
        if(freq[tag[i]]>1){
            if(answer[i]!=x)return false;
            return exact(i+1,x+wire->length[which[tag[i]]]);
        }
        int j=i+1;
        while(j<m && freq[tag[j]]==1)j++;
        int end=j<m?answer[j]:wire->n;
        int maxl=end-x-(j-i-1);
        int center=(end-x)/(j-i);
        for(int iter=0;iter<(j==i+1?1:maxl);iter++){
            int l=(center-1+iter)%maxl+1;
            int h=wire->at[x][l-1];
            if(used[h])continue;
            used[h]=true;
            answer[i]=x;
            if(exact(i+1,x+l))return true;
            used[h]=false;
        }
        return false;
    }
    bool solve(int i,int x,int mass){
        ++nodes;
        if(x>wire->n-(m-i))return false;
        int j=i;
        while(j<m && freq[tag[j]]==1)j++;
        if(j==m){
            if(mass<threshold || (!trim && i==m && x!=wire->n))return false;
            return exact(0,trim?answer[0]:0);
        }
        int low=x+j-i,high=i==j && (!trim || i)?x:wire->n-(m-j);
        int h=tag[j];
        if(which[h]>=0){
            int id=which[h];
            for(int start:wire->pos[id])if(low<=start && start<=high){
                answer[j]=start;
                if(solve(j+1,start+wire->length[id],mass))return true;
            }
        }else{
            for(int start=low;start<=high;start++){
                for(auto it:wire->candidates[start]){
                    int id=it.bag;
                    if(used[id])continue;
                    const auto &p=wire->pos[id];
                    if(p.end()-lower_bound(p.begin(),p.end(),start)<freq[h])continue;
                    int last=start;
                    bool feasible=true;
                    for(int k=j+1,prev=j;k<m;k++)if(tag[k]==h){
                        auto next=lower_bound(p.begin(),p.end(),last+it.length+k-prev-1);
                        if(next==p.end() || *next+it.length>wire->n-(m-1-k)){
                            feasible=false;break;
                        }
                        last=*next;prev=k;
                    }
                    if(!feasible)continue;
                    int newmass=mass+it.length*(freq[h]-1);
                    if(newmass+bound[j]<threshold)continue;
                    answer[j]=start;
                    which[h]=id;used[id]=true;
                    if(solve(j+1,start+it.length,newmass))return true;
                    which[h]=-1;used[id]=false;
                }
            }
        }
        return false;
    }
    Search(int m,int *tag,int threshold):threshold(threshold),m(m),tag(tag),used(wire->pos.size(),false){
        fill(which,which+150,-1);
        int first[150];
        for(int i=0;i<m;i++)if(!freq[tag[i]]++)first[tag[i]]=i;
        for(int i=0;i<m;i++){
            int b=0;
            for(int h=0;h<m;h++)if(freq[h]>1 && first[h]>i){
                int maxl=0;
                for(int k=0;k<wire->n;k++)for(auto t:wire->candidates[k])
                    if((int)wire->pos[t.bag].size()>=freq[h])maxl=max(maxl,t.length);
                b+=maxl*(freq[h]-1);
            }
            bound[i]=b;
        }
    }
};
extern "C" long long search(int m,int *tag,int threshold,int *out){
    Search s(m,tag,threshold);
    bool ok=s.solve(0,0,0);
    if(ok)copy(s.answer,s.answer+m,out);
    return ok?s.nodes:-s.nodes;
}
extern "C" long long complete(int m,int *tag,int threshold,int *out){
    Search s(m,tag,threshold);
    s.trim=true;
    bool ok=s.solve(0,0,0);
    if(ok){
        copy(s.answer,s.answer+m,out);
        out[m]=out[m-1]+wire->length[s.which[tag[m-1]]];
    }
    return ok?s.nodes:-s.nodes;
}
