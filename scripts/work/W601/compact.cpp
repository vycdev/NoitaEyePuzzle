// Exact padded subsequence feasibility with optional span and step bounds.
// No letter names are assigned beyond the tested positions.
#include <iostream>
#include <algorithm>
#include <vector>
#include <array>
#include <cassert>
#include <string>
#include <chrono>
#include <numeric>
using namespace std;
using V=vector<int>;
using Clock=chrono::steady_clock;
constexpr int L=72;
Clock::time_point deadline;
long long visits=0;
struct Choice {int rank; V offsets;};
struct State {
    int lo[L],hi[L];
    bool used[83]{};
    bool done[L]{};
};
struct Search {
    const V& x;
    const V& slot;
    int n,m,last;
    vector<V> groups;
    vector<vector<Choice>> candidates;
    V path;
    int diameter,step;
    bool possible=true;
    Search(const string& t,const V& slot_,const V& x_):x(x_),slot(slot_),n(t.size()),last(x.size()-1),path(n) {
        assert(n<L && int(slot.size())==n && slot[0]==0);
        if(slot.back()>=last) {possible=false;return;}
        for(int i=0;i<n;i++)if(int(t.find(t[i]))==i) {
            V g;
            for(int j=i;j<n;j++)if(t[i]==t[j])g.push_back(j);
            groups.push_back(g);
        }
        stable_sort(groups.begin(),groups.end(),[](auto& a,auto& b){return a.size()>b.size();});
        m=groups.size();
        candidates.resize(m);
        V locations[83];
        for(int i=1;i<=last;i++)locations[x[i]].push_back(i);
        for(int h=0;h<m;h++){
            if(groups[h].size()==1)break;
            for(int v=0;v<83;v++)if(locations[v].size()>=groups[h].size()){
                Choice o{v,{}};
                extend(h,o,locations[v],0,0);
            }
            if(candidates[h].empty()){possible=false;return;}
        }
    }
    void extend(int h,Choice& o,const V& loc,int start,int slack){
        if(o.offsets.size()==groups[h].size()){
            candidates[h].push_back(o);
            return;
        }
        int i=groups[h][o.offsets.size()];
        for(int j=start;j<int(loc.size());j++){
            int d=loc[j]-1-slot[i];
            if(d<slack || slot.back()+d>=last)continue;
            o.offsets.push_back(loc[j]);
            extend(h,o,loc,j+1,d);
            o.offsets.pop_back();
        }
    }
    bool fits(int h,const Choice& option,const State& state)const {
        if(state.used[option.rank])return false;
        int a=groups[h][0];
        for(int j=0;j<int(option.offsets.size());j++){
            int i=groups[h][j],k=option.offsets[j];
            if(k<state.lo[i] || k>state.hi[i] || k-option.offsets.front()>diameter)return false;
            if(j && k-option.offsets[j-1]>(i-a)*step)return false;
            a=i;
        }
        return true;
    }
    bool impose(int i,int k,State& s){
        path[i]=k;
        for(int j=0;j<n;j++){
            int d=slot[j]-slot[i],b=min(diameter,abs(j-i)*step);
            s.lo[j]=max(s.lo[j],k+(j<i?-b:d));
            s.hi[j]=min(s.hi[j],k+(j<i?d:b));
            if(s.hi[j]<s.lo[j])return false;
        }
        return true;
    }
    bool visit(const State& state,int remaining){
        if(!remaining)return true;
        if((++visits&65535)==0 && Clock::now()>deadline){cerr<<"cap\n";exit(2);}
        int least=1000000,chosen=-1;
        for(int h=0;h<m;h++)if(!state.done[h]){
            int cnt=0;
            if(groups[h].size()>1){
                for(auto& o:candidates[h])if(fits(h,o,state) && ++cnt>=least)break;
            }else{
                int i=groups[h][0];
                for(int k=state.lo[i];k<=state.hi[i];k++)
                    if(!state.used[x[k]] && ++cnt>=least)break;
            }
            if(!cnt)return false;
            if(cnt<least){least=cnt;chosen=h;}
        }
        int h=chosen;
        if(groups[h].size()==1){
            int i=groups[h][0];
            for(int k=state.lo[i];k<=state.hi[i];k++)if(!state.used[x[k]]){
                State next=state;
                next.done[h]=true; next.used[x[k]]=true;
                if(impose(i,k,next)&&visit(next,remaining-1))return true;
            }
        }else for(auto& o:candidates[h])if(fits(h,o,state)){
            State next=state;
            next.done[h]=true;next.used[o.rank]=true;
            bool ok=true;
            for(int j=0;j<int(o.offsets.size());j++)
                if(!impose(groups[h][j],o.offsets[j],next)){ok=false;break;}
            if(ok && visit(next,remaining-1))return true;
        }
        return false;
    }
    bool run(int span,int gap){
        if(!possible || span<=slot.back())return false;
        diameter=span-1;step=gap+1;
        State state{};
        for(int i=0;i<n;i++){
            state.lo[i]=1+slot[i];
            state.hi[i]=last-slot.back()+slot[i];
        }
        if(!visit(state,m))return false;
        assert(path.back()-path.front()<=diameter);
        for(int i=1;i<n;i++){
            assert(path[i]-path[i-1]>=slot[i]-slot[i-1]);
            assert(path[i]-path[i-1]<=step);
        }
        return true;
    }
    int optimize(bool span){
        int lo=span?slot.back()+1:0,hi=last;
        while(lo<hi){
            int mid=(lo+hi)/2;
            if(run(span?mid:last,span?last:mid))hi=mid;
            else lo=mid+1;
        }
        assert(run(span?lo:last,span?last:lo));
        return lo;
    }
};
int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    auto start=Clock::now();
    deadline=start+chrono::seconds(1200);
    int id,panels,templates;
    while(cin>>id>>panels>>templates){
        vector<V> xs(panels);
        for(auto& x:xs){
            int n;cin>>n;x.resize(n);for(int& v:x)cin>>v;
        }
        int count=0,bs=999,bg=999;
        for(int q=0;q<templates;q++){
            string t;cin>>t;
            V slots(t.size());
            for(int& v:slots)cin>>v;
            for(int p=0;p<panels;p++){
                Search s(t,slots,xs[p]);
                if(!s.run(999,999))continue;
                count++;
                for(bool span:{true,false}){
                    int best=s.optimize(span);
                    int& result=span?bs:bg;
                    result=min(result,best);
                    if(id==0){
                        cout<<"w "<<q<<" "<<p<<" "<<span<<" "<<best;
                        for(int i:s.path)cout<<" "<<i;
                        cout<<"\n";
                    }
                }
            }
        }
        cout<<id<<" "<<templates<<" "<<count<<" "<<bs<<" "<<bg<<"\n";
    }
    cerr<<visits<<" nodes in "<<chrono::duration<double>(Clock::now()-start).count()<<" seconds\n";
}
