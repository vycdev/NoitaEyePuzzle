#include "common.h"
#include <chrono>

const long long MAX_PAIRS=500000000;
const Mask FULL=one(82)-1;
enum Answer { EMPTY, POSSIBLE, CAP };
using Trace=array<size_t,8>;
void mergeMasks(vector<Mask> &v) {
    sort(v.begin(),v.end());
    v.erase(unique(v.begin(),v.end()),v.end());
}
Answer dp(const Groups &rows,int k,Trace &sizes,long long &work) {
    vector<Mask> current={0};
    for(size_t i=0;i<rows.size();i++) {
        vector<Mask> next;
        for(auto u:current) for(auto v:rows[i]) {
            if(work==MAX_PAIRS) return CAP;
            work++;
            if(sizeOf(u|v)<=k) {
                if(i==rows.size()-1) return POSSIBLE;
                next.push_back(u|v);
            }
        }
        mergeMasks(next);
        sizes[i]=next.size();
        if(next.empty()) return EMPTY;
        current.swap(next);
    }
    return POSSIBLE;
}
Answer complements(const Groups &rows,int left,int right,Mask free,int need,
                   long long &work,bool backwards=true) {
    if(left>right) return POSSIBLE;
    int i=backwards?right:left;
    for(auto forbidden:rows[i]) {
        if(work==MAX_PAIRS) return CAP;
        work++;
        Mask remaining=free&~forbidden;
        if(sizeOf(remaining)<need) continue;
        Answer result=complements(rows,left+!backwards,right-backwards,remaining,need,work,!backwards);
        if(result!=EMPTY) return result;
    }
    return EMPTY;
}
void checks() {
    mt19937 gen(6833);
    for(int t=0;t<500;t++) {
        int n=5+t%3,k=2+t%4;
        Groups families(6);
        for(auto &group:families)
            for(int j=0;j<4;j++) group.push_back((1+gen()%((1<<n)-1)));
        Answer ok=EMPTY;
        for(int subset=0;subset<(1<<n);subset++) if(sizeOf(subset)<=k) {
            bool good=true;
            for(auto &group:families) {
                bool inside=false;
                for(auto u:group) inside|=(u&subset)==u;
                good&=inside;
            }
            if(good) ok=POSSIBLE;
        }
        long long a=0,b=0;
        Trace trace{};
        assert(dp(families,k,trace,a)==ok);
        assert(complements(families,0,5,one(n)-1,n-k,b)==ok);
    }
}
vector<int> topSources(const Packet &w,int cut) {
    Mask targets[83]={};
    for(auto &line:w)
        for(int c=cut;c<int(line.size());c++)
            targets[line[c-1]]|=one(line[c]);
    Order src=identity();
    stable_sort(src.begin(),src.end(),[&](int a,int b){
        return sizeOf(targets[a])>sizeOf(targets[b]);
    });
    return {src.begin(),src.begin()+8};
}
Order transfer(int &s,char sampler) {
    Order links=identity();
    int choices[82];
    for(int i=81;i>=1;i--) choices[i]=step(s,i,sampler);
    for(int i=1;i<=81;i++) swap(links[i],links[choices[i]]);
    return links;
}

Groups sets(const Packet &w,int stop,char base,char sampler,int cut,string update,int extra) {
    int s=234899046;
    Order cards=identity(),pos=identity();
    for(int i=82;i>82-stop;i--) {
        int j=step(s,i,'R');
        swap(cards[i],cards[j]);
    }
    if(base=='D') for(int i=0;i<83;i++) pos[cards[i]]=i;
    Order dest[83];
    for(auto &d:dest) d=transfer(s,sampler);
    for(int i=0;i<extra;i++) step(s,82-i,sampler);
    size_t width=0;
    for(auto &line:w) width=max(width,line.size());
    vector<Order> updatePos(width);
    for(size_t c=cut;c<width;c++) updatePos[c]=transfer(s,sampler);
    Groups result;
    for(int g:topSources(w,cut)) {
        vector<Mask> row;
        for(auto &d:dest) {
            Mask observed=0;
            Order init;
            for(int x=0;x<83;x++)
                init[x]=g==x?82:d[pos[x]-(pos[g]<pos[x])];
            for(auto &line:w) {
                Order ranks=init;
                for(int c=cut;c<int(line.size());c++) if(line[c-1]==g) {
                    int r=ranks[line[c]];
                    assert(r<82);
                    observed|=one(r);
                    if(update=="mix") {
                        for(auto &v:ranks) v=updatePos[c][v];
                    } else if(update=="move") {
                        for(auto &v:ranks) if(v!=82) v=v==r?81:v-(v>r);
                    } else if(update=="swap") {
                        for(auto &v:ranks) v=v==r?81:(v==81?r:v);
                    }
                }
            }
            row.push_back(observed);
        }
        mergeMasks(row);
        int check;
        cin>>check;
        assert(check==int(row.size()));
        for(auto v:row) {
            string word;
            cin>>word;
            Mask ref=0;
            for(char c:word) ref=16*ref+(c<='9'?c-'0':10+c-'a');
            assert(ref==v);
        }
        result.push_back(row);
    }
    return result;
}
int main() {
    checks();
    Packet wires(9);
    for(auto &w:wires) {
        int n;
        cin>>n;
        w.resize(n);
        for(int &x:w) cin>>x;
    }
    cout<<"stop,base,mode,start,update,extra,status,dp,reverse,work1,work2,"
          "U1,U2,U3,U4,U5,U6,U7,U8\n";
    long long total=0;
    for(int stop:{9,82}) for(char base:{'N','D'}) for(char mode:{'R','F'})
        for(int cut:{1,2,3,16,25}) for(string op:{"keep","move","swap","mix"})
            for(int extra:{0,82}) {
                if(extra && (cut!=2 || op!="mix")) continue;
                Groups rows=sets(wires,stop,base,mode,cut,op,extra);
                Trace sizes{};
                long long w1=0,w2=0;
                Answer left=dp(rows,37,sizes,w1);
                Answer right=complements(rows,0,7,FULL,45,w2);
                bool capped=left==CAP || right==CAP;
                assert(capped || left==right);
                total+=w1+w2;
                cout<<stop<<','<<base<<','<<mode<<','<<cut<<','<<op<<','<<extra<<','
                    <<(capped?"UNKNOWN":left==EMPTY?"empty":"survives")
                    <<','<<left<<','<<right<<','<<w1<<','<<w2;
                for(size_t n:sizes) cout<<','<<n;
                cout<<endl;
            }
    cerr<<"{\"tiny\":500,\"comparisons\":"<<total<<"}\n";
}
