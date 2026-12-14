#include "data.hpp"
#include <unordered_set>
#include <memory>
#include <set>
using namespace std;

Data fixed_data;
using Entry=array<int,3>;
struct State {
    int empty=0,peak=0;
    u64 transitions=0;
    vector<int> counts;
};
struct Packet {
    int n,m,end;
    Paths y{};
    int lens[9]{};
};
constexpr int cap=2000000;
struct Test {
    int n;
    Table q[4]{};
    Table inv[4]{};
    Bits forward[4][82][82][3]{};
    int dist[82][82][3]{};
    int width[3]{};
    Test(int n,const Table &a):n(n){
        for(int i=0;i<n;++i)for(int j=0;j<n;++j){
            q[0][i][j]=q[1][n-1-i][j]=a[i][j];
            q[2][i][a[i][j]]=q[3][n-1-i][a[i][j]]=j;
        }
        // Direct solver computes the inverse lookup from a alone.
        for(int d=0;d<4;++d)for(int i=0;i<n;++i)
            for(int y=0;y<n;++y){
                const auto &p=a[(d&1)?n-1-i:i];
                inv[d][i][y]=(d&2)?p[y]:find(p.begin(),p.begin()+n,y)-p.begin();
            }
        for(int s=0;s<3;++s){
            int mult=n==3?1:s==1?55:s==2?15:1;
            int mod=(n==82&&s==2)?41:n;
            int size=n==3?2:s==1?27:30;
            width[s]=n==82&&s==2?15:size;
            for(int i=0;i<n;++i)for(int j=0;j<n;++j){
                int diff=(n+j-i)*mult%mod;
                dist[i][j][s]=(2*diff>mod)?diff-mod:diff;
            }
            for(int k=0;k<n;++k)for(int j=0;j<size;++j){
                int z=(k+(s==0?j:j*n/size))%n;
                for(int d=0;d<4;++d)for(int r=0;r<n;++r)
                    forward[d][r][q[d][r][z]][s]|=bit(k);
            }
        }
    }

    // Test signed diameters after projection. Use positional integers
    // and a sorted frontier of distinct tuples.
    State solve(const Packet &x,Timer &timer){
        vector<u64> states,next;
        State out;
        for(int i=0;i<n;++i){
            u64 key=0;
            for(int j=0;j<x.m;++j)key=key*n+i;
            states.push_back(key);
        }
        for(int c=3;c<x.end;++c){
            if(c>3){
                u64 y=0;
                for(int i=0;i<x.m;++i)if(c<x.lens[i])y=y*n+x.y[i][c-1];
                states.push_back(y);
            }
            next.clear();
            auto merge=[&](){
                sort(next.begin(),next.end());
                next.erase(unique(next.begin(),next.end()),next.end());
            };
            for(u64 code:states){
                timer.step();
                int rows[9];
                for(int i=x.m-1;i>=0;--i)if(c<x.lens[i]){
                    rows[i]=code%n;
                    code/=n;
                }
                for(int d=0;d<4;++d){
                    ++out.transitions;
                    int pivot=-1,lo[3]{},hi[3]{};
                    u64 after=0;
                    for(int i=0;i<x.m;++i)if(c<x.lens[i]){
                        int z=inv[d][rows[i]][x.y[i][c]];
                        if(pivot<0)pivot=z;
                        for(int s=0;s<3;++s){
                            int e=dist[pivot][z][s];
                            lo[s]=min(lo[s],e);hi[s]=max(hi[s],e);
                        }
                        if(c+1<x.lens[i])after=after*n+z;
                    }
                    if(hi[0]-lo[0]<width[0]||hi[1]-lo[1]<width[1]||hi[2]-lo[2]<width[2])
                        next.push_back(after);
                    if(next.size()>=2*cap){
                        merge();
                        if(next.size()>cap){out.empty=-1;return out;}
                    }
                }
            }
            merge();
            if(next.size()>cap){out.empty=-1;return out;}
            out.peak=max(out.peak,int(next.size()));
            out.counts.push_back(int(next.size()));
            if(next.empty()){out.empty=c;break;}
            states.swap(next);
        }
        return out;
    }

    // Replay by forward (column,shift) membership and literal row scans.
    // Key states by fixed fields at surviving panel indices.
    State check(const Packet &x,Timer &timer){
        State out;
        unordered_set<u64> a,b;
        for(int j=0;j<n;++j){
            u64 code=0;
            for(int i=0;i<x.m;++i)code|=u64(j)<<(7*i);
            a.insert(code);
        }
        for(int c=3;c<x.end;++c){
            if(c>3){
                u64 code=0;
                for(int i=0;i<x.m;++i)if(c<x.lens[i])code|=u64(x.y[i][c-1])<<(7*i);
                a.insert(code);
            }
            b.clear();
            for(int d=3;d>=0;--d)for(auto code:a){
                timer.step();
                out.transitions++;
                Bits h=bit(n)-1,j=h,k=h;
                for(int p=x.m-1;p>=0&&(h|j|k);--p)if(c<x.lens[p]){
                    const auto &m=forward[d][(code>>(7*p))&127][x.y[p][c]];
                    h&=m[0];j&=m[1];k&=m[2];
                }
                if(h|j|k){
                    u64 next=0;
                    for(int p=0;p<x.m;++p)if(c+1<x.lens[p]){
                        const auto &row=q[d][(code>>(7*p))&127];
                        int z=find(row.begin(),row.begin()+n,x.y[p][c])-row.begin();
                        next|=u64(z)<<(7*p);
                    }
                    b.insert(next);
                    if(b.size()>cap){out.empty=-1;return out;}
                }
            }
            out.peak=max(out.peak,int(b.size()));
            out.counts.push_back(int(b.size()));
            if(b.empty()){out.empty=c;break;}
            a.swap(b);
        }
        return out;
    }
};

void tiny(){
    Timer timer;
    int total=0,yes=0;
    Table q{};
    for(int r=0;r<3;++r)iota(q[r].begin(),q[r].end(),0);
    for(int it=0;it<216;it++){
        auto t=make_unique<Test>(3,q);
        set<int> prefixes,reachable;
        for(int row=0;row<3;++row)for(int f=0;f<2;++f)
          for(int u=0;u<4;++u)for(int v=0;v<4;++v)
          for(int k=0;k<3;++k)for(int l=0;l<3;++l)
          for(int digits=0;digits<64;++digits){
            int h=0,r=0;
            for(int p=0;p<3;++p){
                int z=((digits>>p&1)+k)%3,y=t->q[u][row][z];
                int x=((digits>>(p+3)&1)+l)%3;
                h=h*3+y;r=r*3+t->q[v][f?z:y][x];
            }
            prefixes.insert(h);reachable.insert(h*27+r);
          }
        for(int i=0;i<729;++i){
            Packet p{3,3,5};
            int num=i;
            for(int c=4;c>=3;--c)for(int j=2;j>=0;--j){
                p.lens[j]=5;p.y[j][c]=num%3;num/=3;
            }
            int expected=reachable.count(i)?0:prefixes.count(i/27)?4:3;
            auto a=t->solve(p,timer),b=t->check(p,timer);
            assert(a.empty==expected&&a.counts==b.counts);
            total++;yes+=!expected;
        }
        for(int r=0;r<3;++r)if(next_permutation(q[r].begin(),q[r].begin()+3))break;
    }
    cout<<"{\"tiny\":"<<total<<",\"possible\":"<<yes<<",\"cpu\":"<<timer.used()<<"}\n";
}

Table at(ifstream &in,int v){
    Table a;
    in.seekg(2*v*sizeof a);
    in.read((char*)&a,sizeof a);assert(in);
    return a;
}
void run(bool plants){
    ifstream in("generated/work_W740/address.bin",ios::binary);
    ifstream controls("generated/work_W740/switch.bin",ios::binary);
    Timer timer;
    int cases=0,pass=0,capped=0,peak=0;
    map<int,int> hist;
    u64 work[2]{};
    double cpu[2]{};
    for(int i=0;i<(plants?128:1324);++i){
        int v=i/2;
        Packet x{82,9,137};
        copy_n(fixed_data.lens,9,x.lens);
        if(plants){
            int a=controls.get();v=a+256*controls.get();
            for(int j=0;j<9;++j)controls.read((char*)&x.y[j][3],x.lens[j]-3);
            assert(controls);
        }else x.y=fixed_data.paths[i%2?3:1];
        auto t=make_unique<Test>(82,at(in,v));
        Timer loop;
        auto a=t->solve(x,timer);
        double one=loop.used();
        auto b=t->check(x,timer);
        cpu[0]+=one;cpu[1]+=loop.used()-one;
        assert(a.empty==b.empty&&a.counts==b.counts);
        if(plants)assert(!a.empty);
        hist[a.empty]++;pass+=!a.empty;capped+=a.empty<0;
        work[0]+=a.transitions;work[1]+=b.transitions;
        peak=max(peak,a.peak);cases++;
        if(i%100==0)cerr<<i<<" cells, "<<timer.used()<<" CPU s\n";
        timer.check();
    }
    cout<<"{\"cases\":"<<cases<<",\"possible\":"<<pass<<",\"capped\":"<<capped<<",\"peak\":"<<peak
        <<",\"transitions\":["<<work[0]<<","<<work[1]<<"],\"cpu\":"<<timer.used()
        <<",\"solver_cpu\":["<<cpu[0]<<","<<cpu[1]<<"],\"first_empty\":{";
    bool comma=false;
    for(auto h:hist){cout<<(comma?",":"")<<"\""<<h.first<<"\":"<<h.second;comma=true;}
    cout<<"}}\n";
}

int main(int argc,char **argv){
    assert(argc==2);
    string mode(argv[1]);
    if(mode=="tiny")tiny();else run(mode=="plants");
}
