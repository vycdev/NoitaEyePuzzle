#include "decision.hpp"
#include <iostream>
#include <fstream>
#include <string>
#include <ctime>
#include <sys/resource.h>
using namespace feedback;

static void tiny(){
    // All four-edge multisets on 3 current letters and 4 contexts, every
    // labelling mod 6. Ground truth by direct table images, including ties in H.
    long total=0,ok=0;
    vector<array<int,12>> tables;
    for(int a=0;a<6;a++) for(int b=0;b<6;b++) for(int c=0;c<6;c++)
    if(a!=b && a!=c && b!=c) for(int h=0;h<1296;h++){
        array<int,12> table;
        int k=h;
        for(int j=0;j<4;j++,k/=6){
            int i=0;
            for(int x:{a,b,c}) table[3*j+i++]=(x+k%6)%6;
        }
        tables.push_back(table);
    }
    for(int a=0;a<12;a++) for(int b=a;b<12;b++) for(int c=b;c<12;c++) for(int d=c;d<12;d++){
        bool possible[1296]{};
        for(auto& t:tables) possible[t[a]+6*(t[b]+6*(t[c]+6*t[d]))]=true;
        for(int m=0;m<1296;m++){
            System s;s.a=3;
            int k=m;
            for(int j:{a,b,c,d}){s.add(j%3,j/3,k%6);k/=6;}
            Reason l=linear<6>(s);
            assert(l==graph<6>(s) && (l==PASS)==possible[m]);
            total++;ok+=possible[m];
        }
    }
    cout<<"tiny "<<tables.size()<<" "<<total<<" "<<ok<<endl;

    // 6 letters, two disjoint triples and three disjoint pairs, all residues.
    // Oracle: enumerate H, read X, count distinct values.
    for(int stride:{3,2}){
        array<int,4> count{};
        for(int m=0;m<46656;m++){
            System s;s.a=6;int k=m;
            for(int j=0;j<6;j++){s.add(j,j/stride,k%6);k/=6;}
            bool good=false;
            for(int h=0;h<(stride==3?36:216) && !good;h++){
                int used=0, shifts[]={h%6,(h/6)%6,h/36};
                for(auto& e:array<Edge,6>{s.edges[0],s.edges[1],s.edges[2],s.edges[3],s.edges[4],s.edges[5]})
                    used|=1<<((e.z+6-shifts[e.h])%6);
                good=(used==63);
            }
            Reason r=graph<6>(s);assert(r==linear<6>(s) && (r==PASS)==good);
            count[r]++;
        }
        assert(count[PACK] && count[PASS]);
        cout<<"pack"<<stride;
        for(int j:count) cout<<" "<<j;
        cout<<endl;
    }
}
using Bytes=vector<uint8_t>;
Bytes readbytes(int n,int bound){
    Bytes b(n);int c;
    for(auto& v:b){cin>>c;assert(cin && c>=0 && c<bound);v=c;}
    return b;
}
struct Record {
    // At most 80, so both a one-based failure position and reason are byte-sized.
    int reached;
    Reason reason;
};
Record check(Test test,int a,Trial u,int from,int end,Trial v={}){
    System s=equations(a,u,end,v);
    int step=v.letters?2:1, lo=from,hi=end;
    Reason why=test(s);
    if(why==PASS) return {end,PASS};
    while(hi>lo+1){
        int mid=(lo+hi)/2;
        s.n=step*mid;
        Reason r=test(s);
        if(r==PASS) lo=mid;
        else {hi=mid;why=r;}
    }
    return {lo,why};
}
void controls(){
    tiny();
    int cases;cin>>cases;
    for(int k=0;k<cases;k++){
        int a,d,expected;cin>>a>>d>>expected;
        Bytes l=readbytes(80,a), r=readbytes(80,a);
        Bytes zl=readbytes(80,82), zr=readbytes(80,82);
        Trial u{l.data(),zl.data(),d},v{r.data(),zr.data(),d};
        for(Test t:{graph<82>,linear<82>}){
            for(auto w:{u,v}) assert(check(t,a,w,0,80).reason==PASS);
            auto ans=check(t,a,u,0,80,v);
            assert(ans.reached==expected && ans.reason==(expected==80?PASS:CYCLE));
        }
    }
    cout<<"plants "<<cases<<endl;
}

struct Book {
    int a;
    Bytes text;
    vector<int> offsets;
    void read() {
        int n,k;
        cin>>a>>n>>k;
        assert(a>=1 && a<=MAXA);
        text=readbytes(n,a);
        offsets.resize(k);
        for(int& i:offsets){cin>>i; assert(cin && i>=0 && i+80<=n);}
    }
};
static double cpu(){return double(clock())/CLOCKS_PER_SEC;}

int main(int argc,char** argv){
    rlimit limit{1500,1500};assert(!setrlimit(RLIMIT_CPU,&limit));
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc>=2);
    if(argv[1][0]=='C'){controls();cout<<"cpu "<<cpu()<<endl;return 0;}
    assert(argc==3);
    bool second=argv[1][0]=='B';
    Test test=second?linear<82>:graph<82>;
    ofstream out(argv[2],ios::binary);
    Book books[2];
    for(auto& b:books)b.read();
    string tag;int id,d;
    while(cin>>tag>>id>>d){
        auto& b=books[id];
        Bytes z[2]={readbytes(80,82),readbytes(80,82)};
        int n=b.offsets.size();
        vector<int> keep[2];
        auto trial=[&](int side,int index){
            return Trial{b.text.data()+b.offsets[index],z[side].data(),d};
        };
        bool stop=false;
        for(int p=0;p<2;p++){
            Bytes codes(2*n);
            for(int j=0;j<n;j++){
                int i=second?n-1-j:j;
                Trial u=trial(p,i);
                Record r=check(test,b.a,u,0,40);
                if(r.reached==40) r=check(test,b.a,u,40,64);
                codes[2*i]=r.reached;codes[2*i+1]=r.reason;
                if(r.reached==64) keep[p].push_back(i);
                if(j%8192==0 && cpu()>1485){stop=true;break;}
            }
            if(stop) break;
            if(second) reverse(keep[p].begin(),keep[p].end());
            out.write((char*)codes.data(),codes.size());
        }
        if(stop){cout<<"cap "<<tag<<" "<<cpu()<<endl;return 2;}
        long long attempted=0;
        for(int i:keep[0]){
            for(int j:keep[1]){
                if(attempted==2000000){stop=true;break;}
                Trial u=trial(0,i),v=trial(1,j);
                // Reverse panel order in the replay. Both sides start afresh.
                if(second) swap(u,v);
                Record r=check(test,b.a,u,0,64,v);
                if(r.reached==64) r=check(test,b.a,u,64,80,v);
                out.put(r.reached);out.put(r.reason);++attempted;
                if(attempted%8192==0 && cpu()>1485){stop=true;break;}
            }
            if(stop)break;
        }
        assert(out.good());
        cout<<tag<<" "<<n<<" "<<keep[0].size()<<" "<<keep[1].size()<<" "<<attempted<<" "<<cpu()<<endl;
        if(cpu()>1485) return 2;
    }
}
