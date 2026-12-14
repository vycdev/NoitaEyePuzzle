// Two existence traversals on the full symmetric segment for a specified endpoint.
// A jumps to the first changed draw used by an inverse proof.
// B splits prefix sign cells, growing them until chronological windows decide.
#include <cstdint>
#include <cassert>
#include <cstdio>
#include <numeric>
#include <algorithm>
#include <array>
#include <vector>
#include <ctime>
#include <cstdlib>
using I=int64_t;
constexpr I P=2147483647;
constexpr int limit=4096,full=38*limit+83;
struct Q {
    I u,v;
    bool operator<(Q t)const {return u*t.v<t.u*v;}
    bool operator==(Q t)const {return u*t.v==t.u*v;}
};
struct Recipe {int a,k,hold,f,m,s;
    int gap()const{return m-1+s;}
    int skip(int j)const{return std::array<int,5>{-1,0,82,j,82-j}[hold];}
};
std::vector<Recipe> menu(int n){
    std::vector<Recipe> out;
    for(int a:{27,30,37}) for(int k:{a,a+1}) for(int h=0;h<5;h++)
    if(n==82+(h>0)) for(int f:{0,1}) for(int m:{a,82}) for(int s:{0,1})
        out.push_back({a,k,h,f,m,s});
    return out;
}
struct Result {
    int answer=0;
    Recipe rule{};
    Q point{};
    int d=0;
    I probes=0,steps=0;
    int span=0,peak=0;
    void print(int x){
        printf("%d %d %d %d %d %d %d %d %lld %lld %d %lld %lld %d %d\n",
            x,answer,rule.a,rule.k,rule.hold,rule.f,rule.m,rule.s,
            (long long)point.u,(long long)point.v,d,(long long)probes,(long long)steps,span,peak);
    }
};
struct Extend{};
struct Unknown{};
struct Switch {int index,after;Q at;};
struct Suffix {
    int visit=0;
    int dates[3]{},names[3]{};
};
struct Direct {
    // At most the last three distinct arrivals can set either eligible cutoff.
    int n,length,epoch=0,used=0;
    Result& result;
    std::vector<Suffix> memory;
    std::vector<Switch> changes;
    std::vector<int> seq;
    Direct(int x,int n,int length,Result& r):n(n),length(length),result(r),memory(length),seq(length) {
        I y=x;
        for(int i=0;i<length;i++){
            int q=((n-1)*y+P/2)/P;
            seq[i]=q;
            int k=n*y/P;
            if(q!=k){
                I u=P-2*((n-1)*y%P),v=2*y-P;
                if(v<0)u=-u,v=-v;
                assert(u>0 && u<v);
                changes.push_back({i,k,{u,v}});
            }
            y=y*1407677000%P;
        }
        std::sort(changes.begin(),changes.end(),[](auto& a,auto& b){return a.at<b.at;});
    }
    int cutoff(int e,int h,int f){
        if(e>=length) throw Extend();
        auto& m=memory[e];
        if(m.visit!=epoch){
            m.visit=epoch;
            bool seen[83]{};
            int count=0;
            for(int j=e;j<e+limit;j++){
                if(j>=length) throw Extend();
                int b=seq[j];
                if(seen[b]) continue;
                seen[b]=true;
                ++count;
                if(count>=81){
                    m.dates[count-81]=j+1;
                    m.names[count-81]=b;
                }
                if(count==n){
                    used=std::max(used,j+1);
                    result.peak=std::max(result.peak,j+1-e);
                    break;
                }
            }
            if(count!=n) throw Unknown();
        }
        int p=1-f;
        if(n==83 && m.names[2]!=h && (!f || m.names[1]!=h)) ++p;
        return m.dates[p];
    }
    bool test(Q a,const std::vector<Recipe>& rules){
        ++epoch; ++result.probes;
        used=0;
        for(auto c:rules){
            int lo=c.gap(),hi=lo+1;
            for(int j=c.k-1;j>=0;j--){
                ++result.steps;
                lo=cutoff(lo,c.skip(j),c.f);
                hi=cutoff(hi,c.skip(j),c.f);
                assert(lo<=hi);
                if(lo==hi) break;
            }
            if(lo<hi){
                result.answer=1;
                result.rule=c;
                result.point=a;
                result.d=lo;
                return true;
            }
        }
        return false;
    }
    bool run(){
        auto rules=menu(n);
        Q left={0,1};
        size_t i=0;
        while(true){
            auto right=i<changes.size()?changes[i].at:Q{1,1};
            if(test({left.u+right.u,left.v+right.v},rules))return true;
            // Events beyond every cutoff used leave this proof unchanged.
            // If such an event shares an abscissa with a relevant one,
            // process the whole group before moving to the next open cell.
            while(i<changes.size()){
                size_t j=i;
                bool relevant=false;
                while(j<changes.size() && changes[i].at==changes[j].at) {
                    relevant|=changes[j].index<used;
                    ++j;
                }
                left=changes[i].at;
                if(relevant) {
                    for(auto q=i;q<j;q++) {
                        int& v=seq[changes[q].index];
                        v=std::max(v,changes[q].after);
                    }
                    if(test(left,rules)) return true;
                }
                while(i<j){
                    seq[changes[i].index]=changes[i].after;
                    ++i;
                }
                if(relevant) break;
            }
            if(i==changes.size()){
                return test({1,1},rules);
            }
        }
    }
};

struct Forward {
    int n,length;
    Result& result;
    std::vector<Recipe> rules;
    std::vector<int> low,upper,flip,label;
    std::vector<Q> samples;
    struct Date {
        int terminal[3]{},name[3]{};
        int get(int h,int f)const{
            return terminal[1-f+int(h>=0 && h!=name[2] && (!f || h!=name[1]))];
        }
    };
    std::vector<Date> table;
    Forward(int x,int n,int length,Result& r):n(n),length(length),result(r),rules(menu(n)),
        low(length),upper(length),flip(length,INT32_MAX),label(length),table(length+1){
        // Different modular step and breakpoint construction.
        std::vector<Switch> changes;
        I y=x;
        for(int i=0;i<length;i++){
            I k=(n-1)*y;
            low[i]=k/P+(2*(k%P)>P);
            upper[i]=(k+y)/P;
            if(low[i]!=upper[i]){
                I b=std::max(low[i],upper[i])*P-k;
                I q=std::abs(2*b-P),d=std::abs(2*y-P);
                changes.push_back({i,upper[i],{q,d}});
            }
            y=(y+P*((16807-y%16807)*5790%16807))/16807;
        }
        std::sort(changes.begin(),changes.end(),[](auto& a,auto& b){return a.at<b.at;});
        Q last{0,1};
        samples.push_back(last);
        for(auto s:changes){
            if(last<s.at){
                samples.push_back({s.at.u+last.u,s.at.v+last.v});
                samples.push_back(s.at);
                last=s.at;
            }
            flip[s.index]=int(samples.size())-1+int(low[s.index]>upper[s.index]);
        }
        samples.push_back({last.u+1,last.v+1});
        samples.push_back({1,1});
    }
    bool trial(int id,int width){
        result.probes++;
        // Sliding windows store physical completion offsets from each start.
        int last[83],freq[3][83]{},head[3]{},need[3]={81,82,83};
        std::fill_n(last,83,-1);
        std::fill_n(table[0].terminal,3,-1);
        for(int j=0;j<width;j++){
            int v=label[j]=id<flip[j]?low[j]:upper[j];
            last[v]=j;
            auto& cur=table[j+1];
            for(int r=0;r<=n-81;r++){
                if(!freq[r][v]++) --need[r];
                if(need[r]>0){
                    cur.terminal[r]=-1; cur.name[r]=-1;
                    if(j>=limit-1) throw Unknown();
                    continue;
                }
                while(need[r]<0 || freq[r][label[head[r]]]>1) {
                    int old=label[head[r]++];
                    if(!--freq[r][old]) ++need[r];
                }
                if(j-head[r]>=limit) throw Unknown();
                result.peak=std::max(result.peak,j+1-head[r]);
                cur.terminal[r]=head[r];
                cur.name[r]=label[head[r]];
            }
            if(n==83 && need[0]==0 && need[2]>0){
                int z=2;
                for(int b=0;b<n;b++) if(last[b]<0) cur.name[z--]=b;
                assert(z==2-need[2]);
            }
        }
        bool more=false;
        for(auto c:rules){
            int lo=c.gap(),hi=lo+1;
            for(int j=c.k-1;j>=0;j--){
                int h=c.skip(j);
                ++result.steps;
                auto lower=[&](int t){
                    int a=0,b=width;
                    while(b-a>1){
                        int mid=(a+b)/2;
                        if(table[mid].get(h,c.f)<t) a=mid; else b=mid;
                    }
                    return b;
                };
                if(table[width].get(h,c.f)<hi){
                    more=true;lo=hi;break;
                }
                lo=lower(lo);hi=lower(hi);
                if(lo==hi) break;
            }
            if(lo<hi){
                result.answer=1;result.rule=c;
                result.d=lo;result.point=samples[id];
                return true;
            }
        }
        if(more) throw Extend();
        return false;
    }
    bool run(){
        std::vector<std::pair<int,int>> live={{0,int(samples.size())}};
        for(int w=1024;!live.empty();w=std::min(length,w*2)){
            std::vector<int> cuts;
            for(int i=0;i<w;i++) if(flip[i]!=INT32_MAX) cuts.push_back(flip[i]);
            std::sort(cuts.begin(),cuts.end());
            std::vector<std::pair<int,int>> next;
            for(auto [lo,hi]:live){
                while(lo<hi){
                    auto it=std::upper_bound(cuts.begin(),cuts.end(),lo);
                    int stop=it==cuts.end()?hi:std::min(hi,*it);
                    try {
                        if(trial(lo,w))return true;
                    } catch(Extend&){
                        next.push_back({lo,stop});
                    }
                    lo=stop;
                }
            }
            if(w==length && !next.empty()) throw Extend();
            live.swap(next);
        }
        return false;
    }
};

int main(int argc,char** argv){
    assert(argc==2);
    clock_t start=clock();
    int x,count=0;
    while(scanf("%d",&x)==1){
        Result r;
        try{
            for(int n:{82,83}){
                for(int l=16384;;l=std::min(l*2,full)){
                    try{
                        r.span=l;
                        if(atoi(argv[1])==0) Direct(x,n,l,r).run();
                        else Forward(x,n,l,r).run();
                        break;
                    }catch(Extend&){if(l==full) throw Unknown();}
                }
                if(r.answer) break;
            }
        }catch(Unknown&){r.answer=-1;}
        r.print(x);
        auto t=double(clock()-start)/CLOCKS_PER_SEC;
        if(++count%100==0){fprintf(stderr,"%d %.6f\n",count,t);fflush(stdout);}
        if(t>1490) return 2;
    }
    fprintf(stderr,"cpu %.6f\n",double(clock()-start)/CLOCKS_PER_SEC);
}
