// Meet the opening and closing rank subsets on equal nine-panel sums.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <iostream>
#include <cassert>
#include <string>
using namespace std;
using u64=uint64_t;
struct Item {u64 total,code;};
int k;
vector<vector<int>> rows(9);
int alphabet;
vector<Item> groups;
u64 weights[83];
void forward_sets(int start,int depth,u64 total,u64 code) {
    for(int x=start;x<alphabet;x++){
        u64 t=total+weights[x],c=code*128+x+1;
        groups.push_back({t,c});
        if(depth+1<k) forward_sets(x+1,depth+1,t,c);
    }
}
void reverse_sets(){
    // Descending rank order, fixed size combination iterator.
    for(int m=1;m<=k;m++){
        vector<int> p(m);
        for(int i=0;i<m;i++) p[i]=m-1-i;
        for(;;){
            u64 code=0,total=0;
            for(int i=0;i<m;i++) {
                code|=u64(p[i]+1)<<(7*i);
                total+=weights[p[i]];
            }
            groups.push_back({total,code});
            int i=m-1;
            while(i>=0 && p[i]==(i?p[i-1]:alphabet)-1)i--;
            if(i<0)break;
            p[i]++;
            for(int j=i+1;j<m;j++)p[j]=m-1-j;
        }
    }
}
bool disjoint(u64 a,u64 b){
    for(;a;a>>=7) for(u64 x=b;x;x>>=7)
        if((a&127)==(x&127)) return false;
    return true;
}
bool replay;
bool viable(u64 a,u64 b) {
    int delta[83]={};
    for(u64 t=a;t;t>>=7) delta[(t&127)-1]=1;
    for(u64 t=b;t;t>>=7) delta[(t&127)-1]=-1;
    int support=0;
    for(const auto &r:rows){
        bool seen=false;
        if(!replay) {
            int bal=0,prev=0;
            for(int x:r) {
                int v=delta[x]; bal+=v;
                if(bal<0 || (v<0 && prev>0)) return false;
                prev=v; seen|=v!=0;
            }
            assert(!bal);
        } else {
            vector<int> ends;
            for(int i=int(r.size())-1;i>=0;i--){
                int t=delta[r[i]];
                if(t<0) ends.push_back(i);
                if(t>0) {
                    if(ends.empty()||ends.back()==i+1)return false;
                    ends.pop_back();seen=true;
                }
            }
            assert(ends.empty());
        }
        support+=seen;
    }
    return support>=3;
}
int main(int argc,char **argv){
    replay=string(argv[1])=="rev";
    cin>>alphabet>>k;
    int count[83][9]={};
    for(int j=0;j<9;j++){
        int n;cin>>n;rows[j].resize(n);
        for(int &x:rows[j]){cin>>x;count[x][j]++;}
    }
    for(int x=0;x<alphabet;x++)for(int j=0;j<9;j++){
        assert(count[x][j]*k<64);
        if(replay) weights[x]=weights[x]*64+std::count(rows[j].begin(),rows[j].end(),x);
        else weights[x]+=u64(count[x][j])<<(7*j);
    }
    size_t number=0,choose=1;
    for(int j=1;j<=k;j++){choose=choose*(alphabet+1-j)/j; number+=choose;}
    groups.reserve(number);
    if(replay) reverse_sets(); else forward_sets(0,0,0,0);
    assert(groups.size()==number);
    sort(groups.begin(),groups.end(),[](Item a,Item b){
        return replay?a.total>b.total:a.total<b.total;
    });
    u64 pairs=0,ok=0,signature=0;
    for(size_t i=0;i<number;){
        size_t end=i+1;
        while(end<number && groups[end].total==groups[i].total)end++;
        for(size_t j=i;j<end;j++) for(size_t t=i;t<j;t++){
            auto a=groups[j].code,b=groups[t].code;
            if(!disjoint(a,b))continue;
            pairs++;
            signature+=(a*173017+b)*(b*173017+a);
            if(viable(a,b)){cout<<a<<" "<<b<<"\n";ok++;}
            if(viable(b,a)){cout<<b<<" "<<a<<"\n";ok++;}
        }
        i=end;
    }
    cout<<number<<" "<<pairs<<" "<<signature<<" "<<ok<<endl;
}
