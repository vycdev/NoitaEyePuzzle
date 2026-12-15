// Cycle orders. A bit represents a possible start of the book, not a letter.
// The two traversals use omitted vs retained columns and gap vs list indexing.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <map>
#include <numeric>
#include <vector>
using namespace std;
using U=unsigned __int128;
U bit(int i){return U(1)<<i;}
const U ALL=bit(82)-1;
U rotateDown(U x,int y){return (x>>y)|((x<<(82-y))&ALL);}
double now(){return double(clock())/CLOCKS_PER_SEC;}

struct Masks{
    // when requiring ordinal j for size m, which starts can print y?
    U allowed[82][5][4];
    // Finnish formula by successive 3-copy gaps. A column with k
    // earlier omissions is displaced k places in the last layer.
    void gaps(uint32_t omit){
        U low=omit,high=low<<30,both=low|high,three=ALL^both;
        U prev[9]{},next[9]{};
        int k=0;
        for(int i=0;i<30;i++){
            if(omit>>i&1){k++;continue;}
            int j=i-k;
            prev[k]|=bit(i);
            prev[8]|=bit(30+i);
            prev[8-k]|=bit(60+j);
            next[8]|=bit(i);
            next[8-k]|=bit(30+i);
            next[k]|=bit(60+j);
        }
        assert(k==8);
        U first=0,second=0;
        for(int y=0;y<82;y++){
            if(y>=22 && y<=30)first|=prev[y-22];
            if(y>=52 && y<=60)second|=next[60-y];
            U last=y<30?0:y<52?high:both;
            allowed[y][2][0]=rotateDown(both^last,y);
            allowed[y][2][1]=rotateDown(last,y);
            allowed[y][3][0]=rotateDown(three^first,y);
            allowed[y][3][1]=rotateDown(first^second,y);
            allowed[y][3][2]=rotateDown(second,y);
        }
    }
    void positions(int low,uint32_t keep){
        int n=(low==2?30:27);
        int slots[30][4],count[30]{},p=0;
        for(int depth=0;depth<=low;depth++)for(int x=0;x<n;x++)
            if(depth<low || (keep>>x&1))slots[x][count[x]++]=p++;
        assert(p==82);
        // Sweep increasing ranks. A site gains an earlier copy exactly
        // when the preceding occurrence enters the inclusive window.
        U change[83][5][4]={};
        for(int x=0;x<n;x++){
            int m=count[x];
            for(int j=0;j<m;j++)for(int h=0;h<m;h++){
                int site=slots[x][j],other=slots[x][(j+m-h)%m];
                change[(site+82-other)%82][m][h]|=bit(site);
            }
        }
        U cur[5][4]={};
        for(int y=0;y<82;y++){
            for(int m=low;m<=low+1;m++){
                for(int h=0;h<m;h++){
                    cur[m][h]|=change[y][m][h];
                    if(h+1<m)cur[m][h]&=~change[y][m][h+1];
                    allowed[y][m][h]=rotateDown(cur[m][h],y);
                }
            }
        }
    }
    void physicalEN(int index){
        int b[82];
        for(int i=0;i<81;i++)b[i]=i%27;
        b[81]=index;
        for(int y=0;y<82;y++)for(int m:{3,4})fill(allowed[y][m],allowed[y][m]+4,U(0));
        for(int a=0;a<82;a++){
            int freq[27]={};
            for(int y=0;y<82;y++){
                int c=b[(a+y)%82];
                allowed[y][3+(c==index)][freq[c]++]|=bit(a);
            }
        }
    }
};
struct Visit{int g,t;vector<int> ys;};
struct Trace{
    vector<Visit> cells;
    vector<vector<int>> byclock;
    vector<int> local,active;
    vector<bool> ends;
    int lane;
    uint64_t passed=0,afterLocal=0,sum=0;
    int first=-1;
    void read(int l){
        lane=l;
        int n;cin>>n;
        map<pair<int,int>,vector<int>> groups;
        int last=0;
        for(int i=0;i<n;i++){
            int g,y,t;cin>>g>>y>>t;
            groups[{g,t}].push_back(y);last=max(last,t);
        }
        byclock.resize(last+1);ends.resize(last+1);
        for(auto& row:groups){
            int g=row.first.first,t=row.first.second;
            byclock[t].push_back(cells.size());
            cells.push_back({g,t,row.second});
        }
        for(int t=0;t<=last;t++){
            int lo=82,hi=-1;
            for(int i:byclock[t])for(int y:cells[i].ys){
                lo=min(lo,y);hi=max(hi,y);
            }
            ends[t]=lo<22 && hi>=60;
            if(ends[t])active.push_back(t);
        }
        int weight[83]{};
        for(int i=0;i<int(cells.size());i++){
            auto& e=cells[i];
            bool many=e.ys.size()>1;
            int y=e.ys[0];
            if(many || (ends[e.t] && y>=22 && y<60)){
                local.push_back(i);
                weight[e.g]+=many?int(e.ys.size())*2:(y>=30 && y<52?4:1);
            }
        }
        // Keep a predecessor's visits adjacent, try the most constrained first.
        sort(local.begin(),local.end(),[&](int i,int j){
            auto& a=cells[i];auto& b=cells[j];
            if(weight[a.g]!=weight[b.g])return weight[a.g]>weight[b.g];
            if(a.g!=b.g)return a.g<b.g;
            return a.ys.size()>b.ys.size();
        });
        if(lane)reverse(active.begin(),active.end());
    }
    inline U exact(const Masks& m,const Visit& e,int r,int s,int low){
        U v=ALL;
        for(int y:e.ys)v&=m.allowed[y][low][r]|m.allowed[y][low+1][s];
        return v;
    }
    // Project any digit pair for this group. In lane 1 forbid matching
    // sizes with unequal ordinals directly, by checking every pair.
    U ordinary(const Masks& m,const Visit& e,int low){
        U v=0;
        if(!lane){
            for(int r=0;r<low;r++)for(int s=0;s<=low;s++)v|=exact(m,e,r,s,low);
            return v;
        }
        for(int y:e.ys)for(int z:e.ys)if(y<z)
            for(int k=low;k<=low+1;k++)for(int i=0;i<k;i++)for(int j=0;j<k;j++)
                if(i!=j)v|=m.allowed[y][k][i]&m.allowed[z][k][j];
        return ALL^v;
    }
    bool check(const Masks& m,int low){
        U d[83];fill(d,d+83,ALL);
        for(int idx:local){
            auto& e=cells[idx];
            U ok;
            if(low==2 && ends[e.t])ok=exact(m,e,0,2,2)|exact(m,e,1,0,2);
            else if(e.ys.size()>1)ok=ordinary(m,e,low);
            else continue;
            if(!(d[e.g]&=ok))return false;
        }
        afterLocal++;
        if(low==3)return true;
        bool changed;
        do{
            changed=false;
            for(int t:active){
                int choices=3;
                for(int i:byclock[t]){
                    auto& e=cells[i];
                    if(!(d[e.g]&exact(m,e,0,2,2)))choices&=2;
                    if(!(d[e.g]&exact(m,e,1,0,2)))choices&=1;
                    if(!choices)return false;
                }
                if(choices!=3)for(int i:byclock[t]){
                    auto& e=cells[i];
                    U ok=choices==1?exact(m,e,0,2,2):exact(m,e,1,0,2);
                    if(d[e.g]&~ok){d[e.g]&=ok;changed=true;}
                }
            }
        }while(changed);
        return true;
    }
    void test(const Masks& m,int low,int label){
        if(check(m,low)){
            passed++;sum+=label;
            if(first<0)first=label;
        }
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int lane,count,low,single;
    double limit;
    while(cin>>lane>>count>>low>>single>>limit){
        double start=now();
        vector<Trace> input(count);
        for(auto& tr:input)tr.read(lane);
        Masks m;
        uint32_t all=(1u<<30)-1;
        int done=0;
        if(low==3){
            for(int j=0;j<27;j++){
                if(single>=0 && single!=j)continue;
                if(lane)m.positions(3,1u<<j);
                else m.physicalEN(j);
                for(auto& tr:input)tr.test(m,3,j);
                done++;
            }
        }else{
            uint32_t pattern=(1u<<(lane?22:8))-1;
            while(pattern<=all){
                uint32_t omit=lane?all^pattern:pattern;
                if(single>=0)omit=single;
                if(lane)m.positions(2,all^omit);else m.gaps(omit);
                for(auto& tr:input)tr.test(m,2,omit);
                done++;
                if(single>=0 || ((done&1023)==0 && now()-start>=limit))break;
                uint32_t u=pattern&-pattern,v=pattern+u;
                pattern=v|(((v^pattern)/u)>>2);
            }
        }
        cout<<done<<" "<<now()-start;
        for(auto& tr:input)cout<<" "<<tr.afterLocal<<" "<<tr.passed<<" "<<tr.sum<<" "<<tr.first;
        cout<<endl;
    }
}
