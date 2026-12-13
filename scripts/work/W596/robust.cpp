// Exact minimum masks with unconstrained padding. All indices into payloads
// are zero based internally, witnesses printed as one-based body positions.
// A source slot i used at i+s consumes slack s. In each track these slacks
// must be nondecreasing. Gaps between constrained slots are filled greedily.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <random>
#include <set>
#include <string>
#include <vector>
using namespace std;
using V=vector<int>;
using Clock=chrono::steady_clock;
constexpr int L=48,T=20;
struct Option {
    unsigned char n=0,v=0,i[8]{},s[8]{};
};
struct State {
    unsigned char lo[L]{},hi[L]{};
    bool used[84]{};
    int missing=0;
    bool legal(const Option& o) const {
        if(used[o.v])return false;
        for(int k=0;k<o.n;k++)if(o.s[k]<lo[o.i[k]] || o.s[k]>hi[o.i[k]])return false;
        return true;
    }
};
struct Letter {
    V at;
    vector<Option> choices[9];
};
struct Search {
    string src;
    int cut,len;
    Letter letters[T];
    V order;
    State initial;
    int place[L]{},best[L]{};
    long long nodes=0;
    Clock::time_point deadline;
    bool stopped=false;
    bool protect=false;
    int tail=0,mandatory=0;
    bool lock[L]{};
    int unbound(const Option& o) const{
        for(int k=0;k<o.n;k++)if(o.i[k]<tail)return 0;
        return o.n;
    }
    Search(string a,string b,const V& x,const V& y,int overlap=-1){
        cut=a.size();src=a+b;len=src.size();
        if(overlap>=0){
            protect=true;tail=len-7;
            for(int i=tail;i<len;i++)
                if(int(src.find(src[i]))>=tail)mandatory++;
            int first=14;
            for(int i=first;i<first+7;i++)lock[i]=true;
            if(!overlap)for(int i=21;i<28;i++)lock[i]=true;
            lock[src.substr(0,3).find('U')]=true;
            for(int i=tail;i<len;i++)lock[i]=true;
        }
        assert(len<=L && x.size()>=a.size() && y.size()>=b.size());
        for(int j=0;j<len;j++){
            initial.hi[j]=(j<cut?x.size()-a.size():y.size()-b.size());
        }
        for(int j=0;j<len;j++){
            if(src.find(src[j])==size_t(j)){
                int h=order.size();assert(h<T);order.push_back(h);
                auto& r=letters[h];
                for(int i=j;i<len;i++)if(src[i]==src[j])r.at.push_back(i);
                assert(r.at.size()<=8);
                Option o;
                for(int v=0;v<83;v++){
                    o.v=v;
                    build(r,x,y,o,0);
                }
                o.v=83;if(none_of(r.at.begin(),r.at.end(),[&](int i){return lock[i];}))r.choices[r.at.size()].push_back(o);
            }
        }
        stable_sort(order.begin(),order.end(),[&](int i,int j){return letters[i].at.size()>letters[j].at.size();});
    }
    void build(Letter& r,const V& x,const V& y,Option& o,int z){
        if(z==int(r.at.size())){
            // The inherently fresh tail occurrences cannot be bound by
            // masking more training slots. Reject any option which alone
            // would take the total beyond three.
            if(protect && r.at.front()<tail && mandatory+unbound(o)>3)return;
            if(o.n)r.choices[z-o.n].push_back(o);
            return;
        }
        int i=r.at[z];
        if(!lock[i])build(r,x,y,o,z+1);
        const V& data=i<cut?x:y;
        int from=(o.n && (o.i[o.n-1]<cut)==(i<cut))?o.s[o.n-1]:0;
        for(int s=from;s<=initial.hi[i];s++){
            if(data[(i<cut?i:i-cut)+s]!=o.v)continue;
            o.i[o.n]=i;o.s[o.n]=s;o.n++;
            build(r,x,y,o,z+1);o.n--;
        }
    }
    bool visit(unsigned left,const State& st,int budget){
        nodes++;
        if((nodes&4095)==0 && Clock::now()>deadline)stopped=true;
        if(stopped)return false;
        if(!left){copy_n(place,len,best);return true;}
        int original=budget;
        int chosen=-1,least=999999,price=0;
        for(int h:order)if(left&(1u<<h)){
            auto& r=letters[h];
            int maxloss=min(int(r.at.size()),budget);
            int loss=0,cnt=0;
            for(;loss<=maxloss;loss++){
                for(auto& o:r.choices[loss])if(st.legal(o) && ++cnt>=min(least,16))break;
                if(cnt)break;
            }
            if(!cnt)return false;
            budget-=loss;
            if(cnt<least){chosen=h;least=cnt;price=loss;}
        }
        auto& r=letters[chosen];
        int maxloss=min(int(r.at.size()),budget+price);
        for(int loss=price;loss<=maxloss;loss++){
            for(auto& o:r.choices[loss]){
                if(!st.legal(o))continue;
                State next=st;
                if(protect && (next.missing+=unbound(o))>3)continue;
                if(o.n)next.used[o.v]=true;
                for(int i:r.at)place[i]=0;
                for(int k=0;k<o.n;k++){
                    int i=o.i[k],s=o.s[k];
                    place[i]=(i<cut?i:i-cut)+s+1;
                    for(int j=i<cut?0:cut;j<i;j++)next.hi[j]=min<int>(next.hi[j],s);
                    for(int j=i+1;j<(i<cut?cut:len);j++)next.lo[j]=max<int>(next.lo[j],s);
                }
                if(visit(left^(1u<<chosen),next,original-loss))return true;
                if(stopped)return false;
            }
        }
        return false;
    }
    bool run(int budget,Clock::time_point until){
        nodes=0;deadline=until;
        if(mandatory>3)return false;
        return visit((1u<<order.size())-1,initial,budget);
    }
};
void tests(){
    mt19937 gen(596);
    for(int z=0;z<300;z++){
        string a,b;V x,y;
        for(int h=0;h<(z%2+1);h++){
            for(int i=0;i<4;i++)(h?b:a)+=char('A'+gen()%4);
            for(int i=0;i<6;i++)(h?y:x).push_back(gen()%5);
        }
        Search s(a,b,x,y);
        int opt=99;
        // Enumerate all partial injections to five symbols. Unused source
        // symbols can be assigned distinct dummy symbols outside the alphabet.
        for(int code=0;code<1296;code++){
            int d[4],m=code,mask=0;bool ok=true;
            for(int& v:d){
                v=m%6;m/=6;
                if(v<5 && (mask&(1<<v)))ok=false;
                if(v<5)mask|=1<<v;
            }
            if(!ok)continue;
            auto penalty=[&](string t,const V& w){
                int dp[5]={0,100,100,100,100};
                for(int v:w)for(int j=t.size();j;j--)
                    dp[j]=min(dp[j],dp[j-1]+int(v!=d[t[j-1]-'A']));
                return dp[t.size()];
            };
            opt=min(opt,penalty(a,x)+penalty(b,y));
        }
        auto until=Clock::now()+chrono::seconds(5);
        assert(s.run(opt,until));
        if(opt)assert(!s.run(opt-1,until) && !s.stopped);
    }
    string a,b;
    for(int i=0;i<12;i++)a+=char('A'+i),b+=char('L'-i);
    for(int i=0;i<24;i++){
        V x,y;for(char c:a)x.push_back(c-'A');
        for(char c:b)y.push_back(c-'A');
        (i<12?x:y)[i%12]=55;
        Search s(a,b,x,y);
        auto until=Clock::now()+chrono::seconds(1);
        assert(s.run(1,until) && !s.run(0,until) && !s.stopped);
    }
}
#ifndef PROTECTED_RUN
int main(int argc,char** argv){
    auto start=Clock::now();
    tests();
    cerr<<"tests passed\n";
    int sec=stoi(argv[1]);string layout=argv[2];
    auto deadline=start+chrono::seconds(sec);
    vector<V> x(9);
    for(auto& row:x){int n,v;cin>>n>>v;assert(v==66);row.resize(n-1);for(int& c:row)cin>>c;}
    string key,a,b;int h;
    while(cin>>key>>a>>b>>h){
        if(key!=layout)continue;
        if(h){a+=b.substr(h);b.clear();}
        vector<Search> cases;
        vector<pair<int,int>> panels;
        for(int p=0;p<9;p++)for(int q=0;q<9;q++)if((p==q)==bool(h)){
            cases.emplace_back(a,b,x[p],h?V{}:x[q],argc>3?h:-1);
            panels.push_back({p,q});
        }
        for(int k=0;k<=int(a.size()+b.size());k++){
            long long nodes=0;
            for(int z=0;z<int(cases.size());z++){
                auto& s=cases[z];
                bool win=s.run(k,deadline);
                nodes+=s.nodes;
                if(win || s.stopped){
                    cout<<(win?"found ":"cap ")<<k<<" "<<z<<" "<<panels[z].first<<" "<<panels[z].second<<" "<<nodes;
                    if(win)for(int j=0;j<s.len;j++)cout<<" "<<s.best[j];
                    cout<<"\n"<<flush;
                    cerr<<chrono::duration<double>(Clock::now()-start).count()<<" seconds\n";
                    return 0;
                }
            }
            cout<<"impossible "<<k<<" "<<cases.size()<<" "<<nodes<<" "<<chrono::duration<double>(Clock::now()-start).count()<<"\n"<<flush;
        }
    }
}

#endif
