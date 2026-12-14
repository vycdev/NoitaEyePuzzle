#define WINDOW_LIB
#include "window.cpp"
#include <unordered_map>
struct Phase:Window {
    vector<unsigned char> total;
    int factor[9]{},minDistinct;
    long calls=0,passed=0;
    int bonus=0;
    bool collect=false;
    Group current=0;
    unordered_map<int,vector<Group>> large;
    // First pass branches on smallest delay domain. Independent pass
    // starts with largest projected panels, breaking ties in index order. Digits always name the same delay vector.
    void assign(int left,Domains ds,int code,int taken) {
        calls++;
        if(__builtin_popcount(taken)+__builtin_popcount(left)<minDistinct) return;
        if(!left) {
            if(!(taken&1)) return;
            if(collect) {
                if(total[code]>=9) large.at(code).push_back(current);
                return;
            }
            ++passed;
            total[code]=min(255,total[code]+bonus);
            return;
        }
        int best=-1,small=1000,zero=taken&1;
        for(int r=left;r;r&=r-1) {
            int i=__builtin_ctz(r);
            if(!ds[i]) return;
            zero|=ds[i]&1;
            int k=mode ? int(c.proj.events[i].size())*(-1) : __builtin_popcount(ds[i]);
            if(k<small) {small=k;best=i;}
        }
        if(!zero) return;
        left^=1<<best;
        for(int mask=ds[best];mask;mask&=mask-1) {
            int a=__builtin_ctz(mask);
            Domains child=ds;
            bool ok=true;
            for(int r=left;r;r&=r-1) {
                int i=__builtin_ctz(r);
                child[i]&=test.allowed[best][i][a];
                if(!child[i]) {ok=false;break;}
            }
            if(ok) assign(left,child,code+factor[best]*a,taken|(1<<a));
        }
    }
    void certify(vector<Group>& groups) {
        for(int i=0;i<int(total.size());i++) if(total[i]>=9) large.emplace(i,vector<Group>{});
        collect=true;
        for(auto g:groups) {
            current=g;
            assert(pairs(g));
            Domains a;a.fill((2<<h)-1);
            assign((1<<m)-1,a,0,0);
        }
        vector<int> left;
        int worst=0;
        long visits=0;
        for(auto& [key,sets]:large) {
            int check=0;
            for(Group g:sets) check+=pop(g)-2;
            assert(check==total[key]);
            visits+=sets.size();
            Group marked=0;
            while(true) {
                int score[83]{};
                int most=0,x=-1;
                for(Group g:sets) if(pop(g&~marked)>2)
                    for(Group v=g&~marked;v;v&=v-1) ++score[least(v)];
                for(int i=0;i<n;i++) {
                    int j=mode?n-1-i:i;
                    if(score[j]>most) {most=score[j];x=j;}
                }
                if(x<0) break;
                marked|=bit(x);
            }
            worst=max(worst,pop(marked));
            for(auto g:sets) assert(pop(g&~marked)<=2);
            if(pop(marked)>=9) left.push_back(key);
        }
        cout<<large.size()<<" "<<visits<<" "<<worst<<" "<<left.size();
        // Precompute all pairwise necessary shift tables even for
        // pairs of cards. Only candidates that pass all tests count.
        if(!left.empty()) {
            vector<pair<Group,Solver>> both;
            for(int i=0;i<n;i++) for(int j=0;j<i;j++) {
                Group g=bit(i)|bit(j);
                if(pairs(g)) both.emplace_back(g,test);
            }
            int low=n*60,undecided=0;
            for(int code:left) {
                array<Group,6> masks{};
                for(auto g:large.at(code)) masks.at(pop(g))|=g;
                int t[9];
                for(int i=0;i<m;i++) t[i]=(code/factor[i])%(h+1);
                for(const auto& [g,a]:both) {
                    bool ok=true;
                    for(int i=0;i<m && ok;i++) for(int j=0;j<i;j++)
                        if(!(a.allowed[i][j][t[i]]>>t[j]&1)) {ok=false;break;}
                    if(ok) masks[2]|=g;
                }
                int weight=0;
                for(int i=0;i<n;i++) {
                    int w=5;
                    while(w>1 && !has(masks[w],i)) --w;
                    weight+=60/w;
                }
                low=min(low,weight);
                if(weight<=37*60) ++undecided;
            }
            cout<<" "<<low<<" "<<undecided;
        } else cout<<" 0 0";
        cout<<endl;
    }
    void process(int length,int detail) {
        rows.resize(m);
        int range=1;
        for(int i=0;i<m;i++) {
            int k;cin>>k;
            rows[i].resize(k);
            for(int& x:rows[i]) cin>>x;
            factor[i]=range;range*=h+1;
        }
        total.resize(range);
        vector<Group> groups;
        test.h=h;test.m=m;
        for(int i=0;i<length;i++) {
            uint64_t lo,hi;cin>>lo>>hi;
            Group g=lo|(Group(hi)<<64);
            groups.push_back(g);
            bonus=pop(g)-2;
            assert(bonus>=1 && pairs(g));
            Domains a;a.fill((2<<h)-1);
            assign((1<<m)-1,a,0,0);
        }
        if(detail==2) {certify(groups);return;}
        array<long,256> histogram{};
        uint64_t checksum=0;
        for(int code=0;code<range;code++) {
            int v=total[code];
            histogram[v]++;
            if(v) checksum=checksum*1000003+code*257ULL+v;
        }
        cout<<calls<<" "<<passed<<" "<<checksum<<"\n";
        for(auto k:histogram) cout<<k<<" ";
        cout<<"\n";
        if(detail || accumulate(histogram.begin()+9,histogram.end(),0L)<=2000000) {
            int need=detail?1:9;
            for(int i=0;i<range;i++) if(total[i]>=need) cout<<i<<" "<<int(total[i])<<" ";
        }
        cout<<endl;
    }
};
int main(){
    ios::sync_with_stdio(false);
    while(true) {
        Phase t;
        int length,detail;
        if(!(cin>>t.mode>>t.n>>t.m>>t.p>>t.h>>t.minDistinct>>length>>detail)) return 0;
        t.process(length,detail);
    }
}
