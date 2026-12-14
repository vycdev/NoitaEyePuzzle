// W708 follow-up 3. Batch over fixed moves at the same node of the switch tree.
// Mode 0 tracks each requested card through the chosen operation times.
// Mode 1 gathers actual cards and searches the current list, panels reversed.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstring>
#include <iostream>
#include <map>
#include <numeric>
#include <vector>
using namespace std;
using B=unsigned __int128;
using I=long long;
constexpr int N=83;
constexpr B bit(int v){return B(1)<<v;}
using List=array<unsigned char,N>;
int sub(int x,int y){return x<y?x+N-y:x-y;}
int add(int x,int y){return x+y>=N?x+y-N:x+y;}
int position(const List &z,int c){
    auto p=(const unsigned char*)memchr(z.data(),c,N);
    assert(p);return int(p-z.data());
}
List identity(){
    List x; iota(x.begin(),x.end(),0); return x;
}
List inverse(const List &x){
    List y;for(int i=0;i<N;i++) y[x[i]]=i;return y;
}
List push(int s,int a,int b,int f){
    List dest=identity();
    for(int i=0;i<a;i++) dest[add(s,i)]=add(s,b+((f&1)?a-1-i:i));
    for(int j=0;j<b;j++) dest[add(s,a+j)]=add(s,(f&2)?b-1-j:j);
    return dest;
}
List gather(int s,int a,int b,int f){
    List z=identity();
    rotate(z.begin(),z.begin()+s,z.end());
    if(f&1) reverse(z.begin(),z.begin()+a);
    if(f&2) reverse(z.begin()+a,z.begin()+a+b);
    rotate(z.begin(),z.begin()+a,z.begin()+a+b);
    rotate(z.begin(),z.end()-s,z.end());
    return z;
}
List progression(int s,int d,int n,int form,bool physical){
    List z=identity();
    if(physical){
        int v=s;
        List at{},line{};
        for(int i=0;i<n;i++){at[i]=line[i]=v;v=add(v,d);}
        if(form==0) reverse(line.begin(),line.begin()+n);
        else rotate(line.begin(),line.begin()+(form==1?1:n-1),line.begin()+n);
        for(int i=0;i<n;i++) z[at[i]]=line[i];
    }else{
        for(int i=0;i<n;i++){
            int j=form==0?n-1-i:(i+(form==1?n-1:1))%n;
            z[(s+i*d)%N]=(s+j*d)%N;
        }
    }
    return z;
}
vector<List> menu(bool physical,bool affine,bool report=true){
    vector<List> ops;
    ops.reserve(affine?N*(N-1)*N*3:1129796);
    if(affine){
        for(int s=0;s<N;s++) for(int d=1;d<N;d++)
            for(int n=1;n<=N;n++) for(int k=0;k<3;k++){
                List z=progression(s,d,n,k,physical);
                if(physical) assert(inverse(z)==progression(s,d,n,k,false));
                ops.push_back(z);
            }
    }else for(int s=0;s<N;s++) for(int a=1;a<N;a++)
        for(int b=1;a+b<=N;b++) for(int f=0;f<4;f++){
            List z=physical?gather(s,a,b,f):push(s,a,b,f);
            if(physical) assert(inverse(z)==push(s,a,b,f));
            ops.push_back(z);
        }
    assert(ops.size()==(affine?N*(N-1)*N*3:1129796));
    sort(ops.begin(),ops.end());
    map<int,int> mult;
    size_t i=0,m=0;
    while(i<ops.size()){
        size_t j=i+1;
        while(j<ops.size() && ops[j]==ops[i]) j++;
        ++mult[int(j-i)];
        ops[m++]=ops[i];i=j;
    }
    ops.resize(m);
    if(report) for(auto [k,v]:mult) cout<<"mult "<<k<<" "<<v<<'\n';
    if(affine){
        auto packets=menu(physical,false,false);
        size_t a=0,b=0,hits=0;
        while(a<ops.size() && b<packets.size()){
            if(ops[a]==packets[b]){++a;++b;++hits;}
            else if(ops[a]<packets[b]) ++a;
            else ++b;
        }
        cout<<"packets "<<hits<<'\n';
    }
    return ops;
}
struct Sheet{
    List z,ip;
    vector<vector<int>> y;
    void read(bool physical){
        int n,m; cin>>n>>m;
        assert(n==N);
        for(int i=0,v;i<n;i++){cin>>v; z[i]=v;}
        ip=inverse(z);
        y.resize(m);
        for(auto &r:y){
            int k;cin>>k;
            assert(k<=140);
            r.resize(k);for(int &x:r) cin>>x;
        }
        if(physical) reverse(y.begin(),y.end());
        assert(cin);
    }
};
struct Tally{
    I splits=0,incidences=0,branches=0,killed=0,complete=0,pre=0,roots=0,open=0;
    I limit=20000000;
    bool cap=false;
    int high=0,last=0;
};
struct Path{
    B bank,ban;
    int k,t,phase,op,depth;
    unsigned char data[140]; // relative phase of each firing OR a physical list
};
template<bool physical>
struct Machine{
    const Sheet &p;
    const vector<List> &ops;
    Tally &stats;
    const int d,h;
    int stop[9]={},offset[9]={};
    Path root{};
    vector<unsigned char> seen;
    int block=0;
    bool extend(Path &r,int v) const {
        if(physical){
            // Ordinary card at v lands at v-d, independent of deck state.
            r.bank|=bit(v);
            if(v!=h) r.ban|=bit(sub(v,d));
            return !(r.bank&r.ban);
        }
        // Check the two directed edges incident to a new reader.
        if(r.bank&bit(v)) return true;
        int ahead=add(v,d);
        if((v!=h && (r.bank&bit(sub(v,d)))) || (ahead!=h && (r.bank&bit(ahead)))) return false;
        r.bank|=bit(v);return true;
    }
    bool prepare(){
        root.bank=bit(h);
        for(int k=0;k<int(p.y.size());k++){
            int t=0,z=0;
            List deck=p.z;
            for(int c:p.y[k]){
                int v;
                if(physical){
                    v=position(deck,c);
                    rotate(deck.begin(),deck.begin()+d,deck.end());
                }else v=sub(p.ip[c],z);
                if(!extend(root,v)){stats.last=max(stats.last,t+1); return false;}
                ++t; z=add(z,d);
                if(v==h) break;
            }
            stop[k]=t; offset[k]=z;
        }
        return true;
    }
    bool reset(Path &r) const {
        while(r.k<int(p.y.size()) && stop[r.k]==int(p.y[r.k].size())) ++r.k;
        if(r.k==int(p.y.size())) return false;
        r.t=stop[r.k];r.phase=offset[r.k];r.depth=0;
        if(physical) memcpy(r.data,p.z.data(),N);
        return true;
    }
    void apply(Path &r) const {
        if(physical){
            List z;
            auto &pull=ops[r.op];
            for(int j=0;j<N;j++) z[j]=r.data[add(pull[j],r.phase)];
            memcpy(r.data,z.data(),N);r.phase=0;
        }else r.data[r.depth++]=r.phase;
    }
    int read(const Path &r,int c) const {
        if(physical){
            auto a=(const unsigned char*)memchr(r.data,c,N);
            assert(a);
            return sub(int(a-r.data),r.phase);
        }
        int x=p.ip[c];
        for(int j=0;j<r.depth;j++){
            int off=r.data[j];
            x=add(ops[r.op][sub(x,off)],off);
        }
        return sub(x,r.phase);
    }
    // Return 0 for conflict, 1 for another switch, 2 for a full path.
    int next(Path &r,bool fire) const {
        if(fire) apply(r);
        auto &row=p.y[r.k];
        while(r.t<int(row.size())){
            int v=read(r,row[r.t++]);
            r.phase=add(r.phase,d);
            if(!extend(r,v)){stats.last=max(stats.last,r.t);return 0;}
            if(v==h && r.t<int(row.size())) return 1;
        }
        ++r.k;
        return reset(r)?1:2;
    }
    void branch(const vector<Path> &current,int depth){
        if(current.empty() || stats.cap) return;
        if(stats.splits>=stats.limit){stats.cap=true;return;}
        ++stats.splits; stats.incidences+=current.size(); stats.high=max(stats.high,depth);
        vector<Path> children;
        for(int b=0;b<=1;b++){
            children.clear();
            for(auto &base:current){
                if(seen[base.op-block]) continue;
                Path row=base;
                int status=next(row,b^physical);
                ++stats.branches;
                if(status==0) stats.killed++;
                if(status==1) children.push_back(row);
                if(status==2){seen[row.op-block]=1; stats.complete++;}
            }
            branch(children,depth+1);
            if(stats.cap) return;
        }
    }
    void search(){
        if(!prepare()){ stats.pre+=ops.size();return;}
        ++stats.roots;
        if(!reset(root)){stats.complete+=ops.size();return;}
        constexpr int batch=8192;
        for(block=0;block<int(ops.size());block+=batch){
            int m=min(batch,int(ops.size())-block);
            seen.assign(m,0);
            vector<Path> start(m,root);
            for(int i=0;i<m;i++) start[i].op=i+block;
            branch(start,1);
            if(stats.cap) return;
        }
    }
    void known(){
        for(int k=0;k<int(p.y.size());k++){
            Path r{};r.op=0;r.bank=bit(h);
            if(physical) memcpy(r.data,p.z.data(),N);
            for(int c:p.y[k]){
                int expected,fire; cin>>expected>>fire;
                int v=read(r,c);
                assert(v==expected && (!fire || v==h));
                r.phase=add(r.phase,d);
                if(fire) apply(r);
            }
        }
    }
};
template<bool physical>
void driver(bool check,bool solo,bool affine){
    vector<List> ops;
    if(solo){
        int n;cin>>n;
        ops.resize(n);
        for(List &x:ops) for(int j=0,v;j<N;j++){cin>>v;x[j]=v;}
    }else if(!check){
        ops=menu(physical,affine);
        int n,hits=0;cin>>n;
        for(int i=0;i<n;i++){
            List x;
            for(int j=0,v;j<N;j++){cin>>v;x[j]=v;}
            hits+=binary_search(ops.begin(),ops.end(),physical?inverse(x):x);
        }
        cout<<"menu "<<ops.size()<<" "<<hits<<endl;
    }
    string key;int f;
    map<string,I> spent;
    while(cin>>key>>f){
        auto t0=chrono::steady_clock::now();
        Sheet p;p.read(physical);
        Tally t;
        string group=key.substr(0,key.find('_'))+to_string(f);
        if(solo){
            assert(p.y.size()==1);
            t.limit-=spent[group];
        }
        if(check){
            int d,h,s,a,b,flg,known;
            cin>>d>>h>>s>>a>>b>>flg>>known;
            ops={affine?progression(s,a,b,flg,physical):(physical?gather(s,a,b,flg):push(s,a,b,flg))};
            Machine<physical> run{p,ops,t,d,h,{}, {}, {}, {}, 0};
            if(known) run.known();
            else run.search();
        }else{
            for(int d=1;d<N&&!t.cap;d++) for(int h=0;h<N&&!t.cap;h++){
                Machine<physical> run{p,ops,t,d,h,{}, {}, {}, {}, 0};
                run.search();
            }
        }
        if(!t.cap && !t.complete){
            assert(t.branches==2*t.incidences);
            assert(t.killed==t.incidences+t.roots*(I)ops.size());
        }
        double elapsed=chrono::duration<double>(chrono::steady_clock::now()-t0).count();
        if(solo) spent[group]+=t.splits;
        cout<<key<<' '<<f<<' '<<t.pre<<' '<<t.roots<<' '<<t.splits<<' '<<t.incidences<<' '
            <<t.branches<<' '<<t.killed<<' '<<t.complete<<' '<<t.cap<<' '<<t.high<<' '<<elapsed;
        if(solo || check) cout<<' '<<t.last;
        cout<<'\n';
        if(!check){cout.flush();cerr<<key<<" c"<<f<<" physical="<<physical<<" time "<<elapsed
            <<" splits "<<t.splits<<" live "<<t.complete<<" cap "<<t.cap<<endl;}
    }
}
int main(int argc,char **argv){
    assert(argc==3);
    string cmd=argv[2];
    bool test=cmd=="test"||cmd=="atest", solo=cmd=="solo", affine=cmd=="affine"||cmd=="atest";
    if(string(argv[1])=="list") driver<true>(test,solo,affine);
    else driver<false>(test,solo,affine);
}
