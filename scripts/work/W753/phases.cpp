// W753 Follow-up 2. Staggered starts, independent shift per global word.
// Input rows are event residues. Output contains no assignment or path.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <vector>
using namespace std;
using Bits = unsigned __int128;
using Pos = array<int,9>;
constexpr int LIMIT=2000000;

Bits bit(int x) {return Bits(1)<<x;}
int weight(Bits x) {return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
int low(Bits x) {
    return uint64_t(x) ? __builtin_ctzll(x) : 64+__builtin_ctzll(x>>64);
}

struct Step {
    Bits diff=0;
    int end=-1;
};

int n, a, k, m, d, route;
array<vector<int>,9> row;
array<vector<array<Step,82>>,9> table;
long long visits;
bool shared, suffix;
int forkAt;
int states;
struct Capped {};

void touch() {
    if (++states>LIMIT || ((++visits & 16383)==0 && clock()>1498.*CLOCKS_PER_SEC)) throw Capped();
}

// A. Enumerate permissible first occurrences by word. New panels use negative
// offsets, counting up to zero. End positions remain fixed.
void build() {
    for(int i=0;i<m;i++) {
        const auto &r=row[i];
        int h=r.size();
        table[i].clear();
        table[i].resize(h);
        array<int,82> next;
        next.fill(h);
        for(int p=h-1;p>=0;p--) {
            next[r[p]]=p;
            for(int b=0;b<n;b++) {
                int t=next[b];
                if((t==p && !(suffix && p==0)) || t>p+k) continue;
                Step &e=table[i][p][b];
                e.end=min(h,t+1);
                for(int j=p;j<t;j++) e.diff |= bit((r[j]+n-b)%n);
            }
        }
    }
}

bool first(Pos pos, Bits prior) {
    // When enabled the caller has certified the relaxed suffix independently.
    if(pos[0]>=0 && pos[0]==pos[1] && pos[0]<=forkAt) return false;
    array<int,9> live;
    int count=0;
    bool pending=false;
    for(int i=0;i<m;i++) {
        if(pos[i]<0) {pending=true; pos[i]++;}
        else if(pos[i]<(int)row[i].size()) live[count++]=i;
    }
    if(!count && !pending) return true;
    touch();
    if(!count) return first(pos,prior);
    for(int b=0;b<n;b++) {
        Bits mask=prior;
        Pos dest=pos;
        int j=0;
        for(;j<count;j++) {
            int i=live[j];
            const Step &edge=table[i][pos[i]][b];
            if(edge.end<0) break;
            dest[i]=edge.end;
            mask|=edge.diff;
        }
        if(j==count && weight(mask)<a && first(dest,shared?mask:0)) return true;
    }
    return false;
}

// B. Insert cohorts at their global word number. A long remainder must
// have its delimiter within the next k+1 events. Then walk event by event,
// with a different explicit space value, carrying the actual codes.
Pos entry;
bool scan(int w, Pos pos, Bits old) {
    if(w>=d && pos[0]==pos[1] && pos[1]<=forkAt) return false;
    Bits possible=bit(n)-1, blocked=0;
    int count=0;
    for(int i=m-1;i>=0;i--) {
        if(entry[i]>w || pos[i]==(int)row[i].size()) continue;
        count++;
        if(!suffix || w!=0) blocked |= bit(row[i][pos[i]]);
        if(pos[i]+k<(int)row[i].size()) {
            Bits can=0;
            for(int j=(suffix && w==0 ? 0 : 1);j<=k;j++) can|=bit(row[i][pos[i]+j]);
            possible &= can;
            if(!(possible&~blocked)) break;
        }
    }
    if(!count && w>=d) return true;
    touch();
    if(!count) return scan(w+1,pos,old);
    possible &= ~blocked;
    while(possible) {
        int b=low(possible);
        possible&=possible-1;
        int shift=(b+1)%n; // code n-1 means a space
        Pos cursor=pos;
        Bits used=old;
        bool bad=false;
        for(int i=m-1;i>=0 && !bad;i--) {
            if(entry[i]>w) continue;
            int letters=0;
            while(cursor[i]<(int)row[i].size()) {
                int x=row[i][cursor[i]++]-shift;
                if(x<0) x+=n;
                if(x==n-1) {bad=letters==0 && !(suffix && w==0); break;}
                used|=bit(x);
                if(++letters>k) {bad=true; break;}
            }
        }
        if(!bad && weight(used)<a && scan(w+1,cursor,shared?used:0)) return true;
    }
    return false;
}

int solve(bool common) {
    shared=common;
    states=0;
    try {
        if(route) return scan(0,{},0);
        Pos p{};
        for(int i=0;i<m;i++) p[i]=-entry[i];
        return first(p,0);
    } catch(Capped&) {return -1;}
}

int main(int argc,char **argv) {
    assert(argc==2 || argc==3);
    route=stoi(argv[1]);
    suffix=argc==3 && string(argv[2])=="suffix";
    while(cin>>n>>a>>k>>m>>d) {
        assert(m<=9 && n<=82 && d<=3 && a<=n && k>0);
        int total=1;
        for(int i=0;i<m;i++) {
            int h;
            cin>>h;
            row[i].resize(h);
            for(int &v:row[i]) {cin>>v; assert(v>=0 && v<n);}
            total*=d+1;
        }
        forkAt=-1;
        if(argc==3 && string(argv[2])=="sync") {
            assert(m==2 && d>0);
            forkAt=0;
            while(forkAt<(int)min(row[0].size(),row[1].size())
                  && row[0][forkAt]==row[1][forkAt]) ++forkAt;
            assert(forkAt<(int)min(row[0].size(),row[1].size()));
        }
        if(route==0) build();
        if(argc==3) {
            assert(d==0 || (m==2 && (string(argv[2])=="gap" || forkAt>=0)));
            entry.fill(0);
            if(d) entry[1]=d;
            int status=solve(true);
            cout<<status<<" "<<min(states,LIMIT)<<" "<<double(clock())/CLOCKS_PER_SEC<<"\n";
            if(clock()>1495.*CLOCKS_PER_SEC) return 2;
            continue;
        }
        long long calls[2]={}, peak[2]={};
        for(int span=0;span<=d;span++) {
            int vectors=0,fresh=0,scatter=0,unknown=0;
            uint64_t signature=0;
            for(int code=0;code<total;code++) {
                int x=code;
                for(int i=0;i<m;i++) {entry[i]=x%(d+1); x/=d+1;}
                if(*min_element(entry.begin(),entry.begin()+m)!=0 ||
                   *max_element(entry.begin(),entry.begin()+m)!=span) continue;
                vectors++;
                int result=solve(false);
                peak[0]=max<long long>(peak[0],states);
                calls[0]+=states;
                if(result<0) unknown++;
                if(result==1) {
                    fresh++;
                    int ok=solve(true);
                    peak[1]=max<long long>(peak[1],states);
                    calls[1]+=states;
                    if(ok<0) unknown++;
                    if(ok==1) scatter++;
                    signature=signature*1000003+4*code+ok+2;
                }
                if(clock()>1499.*CLOCKS_PER_SEC) return 2;
            }
            cout<<vectors<<' '<<fresh<<' '<<scatter<<' '<<unknown<<' '<<signature<<' ';
        }
        cout<<calls[0]<<' '<<calls[1]<<' '<<peak[0]<<' '<<peak[1]<<' '<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
}
