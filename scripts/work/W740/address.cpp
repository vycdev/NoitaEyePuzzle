#include "data.hpp"
#include <numeric>
using namespace std;

Data fixed_data;
using Fail=array<int,3>;
struct Field{
    int n,panels,stop;
    Paths y{};
    int lens[9];
    struct Ele {int parent,y,prior;};
    array<Ele,9> compact[137];
    int count[137]{};
    void prepare(){
        int parent[9]{};
        for(int c=3;c<stop;++c){
            int next[9]{};
            for(int j=0;j<panels;++j)if(c<lens[j]){
                int k=0;
                for(;k<count[c];++k)if(compact[c][k].parent==parent[j]&&compact[c][k].y==y[j][c])break;
                if(k==count[c]){
                    compact[c][k]={parent[j],y[j][c],y[j][c-1]};
                    ++count[c];
                }
                next[j]=k;
            }
            copy_n(next,panels,parent);
        }
    }
};

struct Direct {
    Table inv;
    Bits ok[82][3]{};
    const Field &f;
    Direct(const Field &f,const Table &q):f(f){
        int n=f.n;
        for(int r=0;r<n;++r)for(int z=0;z<n;++z)inv[r][q[r][z]]=z;
        for(int k=0;k<n;++k)for(int s=0;s<3;++s){
            int m=n==82?(s==1?27:30):(s==1?1:2);
            for(int j=0;j<m;++j)ok[(k+(s==0?j:n*j/m))%n][s]|=bit(k);
        }
    }
    Fail test(const Row &r,int init,bool zfeed,int start,int stop)const{
        int prev[9]{},now[9];
        Fail bad={f.stop,f.stop,f.stop};
        int remaining=3;
        for(int c=start;c<stop;++c){
            Bits a=0,b=0,d=0;
            for(int j=0;j<f.count[c];++j){
                const auto &x=f.compact[c][j];
                int row=c==3?init:r[zfeed?prev[x.parent]:x.prior];
                int z=now[j]=inv[row][x.y];
                if(j==0){a=ok[z][0];b=ok[z][1];d=ok[z][2];}
                else {a&=ok[z][0];b&=ok[z][1];d&=ok[z][2];}
            }
            if(!a&&bad[0]==f.stop){bad[0]=c;--remaining;}
            if(!b&&bad[1]==f.stop){bad[1]=c;--remaining;}
            if(!d&&bad[2]==f.stop){bad[2]=c;--remaining;}
            if(!remaining)break;
            if(zfeed)copy_n(now,f.count[c],prev);
        }
        return bad;
    }
};

// For an interval of m points with m <= modulus/2, signed distances
// from any member are unique within the arc. Check the diameter.
// The spread columns project to intervals by 55 mod 82 and 15 mod 41.
struct Span {
    Table inv;
    const Field &f;
    int width[3];
    struct Point{int8_t v[3];};
    Point dist[82][82];
    Span(const Field &f,const Table &q):f(f){
        for(int a=0;a<f.n;++a)for(int b=0;b<f.n;++b){
            inv[a][b]=find(q[a].begin(),q[a].begin()+f.n,b)-q[a].begin();
            assert(inv[a][b]<f.n);
            for(int s=0;s<3;++s){
                int n=f.n==82?(s==2?41:82):(s==2?2:4);
                int p=f.n==82?(s==1?55:s==2?15:1):1;
                width[s]=f.n==82?(s==0?30:s==1?27:15):(s==0?2:1);
                int v=((b-a+f.n)*p)%n;
                dist[a][b].v[s]=int8_t(2*v>=n?v-n:v);
            }
        }
    }
    Fail test(const Row &r,int init,bool zfeed)const{
        int prev[9]{};
        Fail bad={f.stop,f.stop,f.stop};
        int remain=7;
        for(int c=3;c<f.stop;++c){
            Point lo{},hi{};
            int pivot=-1;
            for(int j=0;j<f.panels;++j)if(c<f.lens[j]){
                int y=f.y[j][c];
                int row=c==3?init:r[prev[j]];
                int z=inv[row][y];
                prev[j]=zfeed?z:y;
                if(pivot<0)pivot=z;
                else{
                    Point p=dist[pivot][z];
                    for(int i=0;i<3;++i){
                        lo.v[i]=min(lo.v[i],p.v[i]);
                        hi.v[i]=max(hi.v[i],p.v[i]);
                    }
                }
            }
            for(int i=0;i<3;++i)if((remain>>i&1)&&hi.v[i]-lo.v[i]>=width[i]){
                bad[i]=c;remain^=1<<i;
            }
            if(!remain)break;
        }
        return bad;
    }
};

Table numbered(const Table &base,const Row &h,bool sorted,bool cyclic,bool inverse){
    Table out{};
    for(int i=0;i<82;++i){
        int r=sorted?count_if(h.begin(),h.end(),[&](Byte b){return b<h[i];}):i;
        for(int j=0;j<82;++j){
            int z=base[i][j];
            if(cyclic)z=(z+82-h[i])%82;
            if(inverse)out[r][z]=j;else out[r][j]=z;
        }
    }
    return out;
}

void small(){
    Timer timer;
    int total=0,passed=0;
    for(int i=0;i<256;++i){
        Field f{4,2,5,{},{},{},{}};
        for(int j=0;j<2;++j){
            f.lens[j]=5;
            for(int c=3;c<5;++c)f.y[j][c]=i>>(4*j+2*(c-3))&3;
        }
        f.prepare();
        for(int stride:{1,3}){
            Table q{};
            for(int a=0;a<4;++a)for(int b=0;b<4;++b)q[a][b]=(stride*b+a)%4;
            Direct du(f,q);Span sp(f,q);
            for(int s=0;s<4;++s)for(int t=0;t<4;++t){
                Row r{};
                for(int v=0;v<4;++v)r[v]=(s*v+t)%4;
                for(int init=0;init<4;++init)for(bool use:{false,true}){
                    auto first=du.test(r,init,use,3,5);
                    assert(first==sp.test(r,init,use));
                    for(int shape=0;shape<3;++shape){
                        int end=3;
                        for(int k=0;k<4;++k)for(int l=0;l<4;++l){
                            bool valid[2]={true,true};
                            for(int p=0;p<2;++p){
                                int row=init;
                                for(int j=0;j<2;++j){
                                    bool found=false;
                                    for(int u=0;u<(shape==1?1:2);++u){
                                        int z=(u*(shape==2?2:1)+(j?l:k))%4;
                                        int y=q[row][z];
                                        if(y==f.y[p][3+j]){
                                            row=r[use?z:y];found=true;break;
                                        }
                                    }
                                    if(!found){valid[j]=false;break;}
                                }
                            }
                            if(valid[0])end=max(end,valid[1]?5:4);
                        }
                        assert(end==first[shape]);total++;passed+=(end==5);
                    }
                }
            }
        }
    }
    cout<<"{\"tiny\":"<<total<<",\"possible\":"<<passed<<",\"cpu\":"<<timer.used()<<"}\n";
}

void plants(){
    Timer timer;
    ifstream in("generated/work_W740/strides.txt"),base("generated/work_W740/address.bin",ios::binary);
    int id,a,b,init,fb,s,passed=0;
    while(in>>id>>a>>b>>init>>fb>>s){
        Table q;
        base.seekg(id*sizeof q);base.read((char*)&q,sizeof q);assert(base);
        Field f{82,9,137,{},{},{},{}};
        for(int i=0;i<9;++i){
            f.lens[i]=fixed_data.lens[i];
            for(int c=3;c<f.lens[i];++c){int y;in>>y;assert(in);f.y[i][c]=y;}
        }
        f.prepare();
        Direct du(f,q);Span sp(f,q);
        Row r; for(int j=0;j<82;++j)r[j]=(a*j+b)%82;
        auto first=du.test(r,init,fb,3,137);
        assert(first==sp.test(r,init,fb)&&first[s]==137);
        passed++;
    }
    assert(passed==312);
    cout<<"{\"plants\":"<<passed<<",\"cpu\":"<<timer.used()<<"}\n";
}

using Layer=array<array<Fail,2>,82>;
static Layer tmp[82*82];
u64 hist[2][2][2][4][3][138]{};

void run(){
    ifstream in("generated/work_W740/address.bin",ios::binary),holds("generated/work_W740/holds.bin",ios::binary);
    double cpu[2]={};
    int checked=0;
    u64 total=0,pass=0;
    for(int w=0;w<167;++w){
        Row h;holds.read((char*)&h,sizeof h);assert(holds);
        Row copy=h;sort(copy.begin(),copy.end());
        for(int sorted:{0,1}){
            if(sorted&&adjacent_find(copy.begin(),copy.end())!=copy.end())continue;
            for(int cyc:{0,1})for(int inv:{0,1}){
                Table q;
                in.read((char*)&q,sizeof q);
                auto q2=numbered(fixed_data.raw[w],h,sorted,cyc,inv);
                assert(in&&q==q2);
                for(int deck:{1,3}){
                    Field f{82,9,137,{},{},{},{}};
                    f.y=fixed_data.paths[deck];
                    copy_n(fixed_data.lens,9,f.lens); f.prepare();
                    Timer t;
                    Direct du(f,q);
                    Fail entry[82];
                    for(int r=0;r<82;++r)entry[r]=du.test({},r,false,3,4);
                    for(int a=0;a<82;++a)for(int b=0;b<82;++b){
                        Row addr;
                        for(int j=0;j<82;++j)addr[j]=(a*j+b)%82;
                        auto &layer=tmp[82*a+b];
                        auto yy=du.test(addr,0,false,4,137);
                        for(int r=0;r<82;++r){
                            for(int s=0;s<3;++s)layer[r][0][s]=min(entry[r][s],yy[s]);
                            layer[r][1]=du.test(addr,r,true,3,137);
                        }
                    }
                    cpu[0]+=t.used();
                    Timer t2;
                    Span sp(f,q2);
                    for(int b=0;b<82;++b)for(int a=0;a<82;++a){
                        Row addr;
                        int curr=b;
                        for(int j=0;j<82;++j){addr[j]=curr;curr+=a;if(curr>=82)curr-=82;}
                        int index=gcd(a,82)==1?0:gcd(a,82)==2?1:a?2:3;
                        auto &layer=tmp[82*a+b];
                        for(int r=0;r<82;++r)for(int fb:{0,1}){
                            auto second=sp.test(addr,r,fb);
                            assert(second==layer[r][fb]);
                            for(int s=0;s<3;++s){
                                hist[sorted][cyc][fb][index][s][second[s]]++;
                                total++;pass+=second[s]==137;
                            }
                        }
                    }
                    cpu[1]+=t2.used();
                    if(max(cpu[0],cpu[1])>=1498)throw Timeout{};
                }
                checked++;
            }
        }
        if(!(w%10))cerr<<w+1<<" witnesses, "<<checked<<" banks, "<<pass<<" compatible, CPU "
                        <<cpu[0]<<" + "<<cpu[1]<<endl;
    }
    assert(checked==1324&&in.peek()==EOF&&total==8760134784ULL);
    cout<<"{\"banks\":"<<checked<<",\"tests\":"<<total<<",\"possible\":"<<pass<<",\"cpu\":["<<cpu[0]<<","<<cpu[1]<<"],\"first_empty\":[";
    bool sep=false;
    for(int a:{0,1})for(int b:{0,1})for(int f:{0,1})for(int d=0;d<4;++d)for(int s=0;s<3;++s){
        cout<<(sep?",":"")<<"["<<a<<","<<b<<","<<f<<","<<d<<","<<s<<",{";
        sep=true;
        bool comma=false;
        for(int c=3;c<=137;++c)if(auto v=hist[a][b][f][d][s][c]){
            cout<<(comma?",":"")<<"\""<<c<<"\":"<<v;
            comma=true;
        }
        cout<<"}]";
    }
    cout<<"]}\n";
}
int main(int argc,char **argv){
    assert(argc==2);
    string mode(argv[1]);
    if(mode=="tiny")small();else if(mode=="plants")plants();else run();
}
