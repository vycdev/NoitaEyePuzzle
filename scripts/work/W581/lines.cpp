#define CHARGE_LIB
#include "charges.cpp"
#include <memory>
// Each edge links a rank to one line, possibly at multiple positions.
constexpr int Q=64;
using Cost=array<int,20>;
int target,required;
long long trials,verified,leaves;
struct Edge{
    int r,n=0,slot[6];
    Cost q,hi;
    vector<int> p;
    // Sparse nonzero terms of H, contiguous for each order.
    struct Cell {int i,c,val;};
    vector<Cell> h;
    void init(int id){r=id;n=0;}
};
struct Row{
    vector<const B*> options;
    vector<Edge> edges;
    vector<int> score;
    int peak,pick;
    void add(int r,int a){
        for(auto &e:edges)if(e.r==r){e.slot[e.n++]=a;return;}
        auto &e=edges.emplace_back();e.init(r);e.slot[e.n++]=a;
    }
};
using Rows=vector<Row>;
struct Sum {
    Cost rank[48];
    int n;
    void initialize(Rows &l,int groups){
        n=groups;
        for(int i=0;i<n;i++)rank[i].fill(0);
        for(auto &b:l){
            int d=b.options.size();
            assert(d>0);
            b.score.assign(d,0);
            for(auto &e:b.edges){
                e.p.assign(d,0);
                e.h.clear();e.h.reserve(d*e.n);
                e.hi.fill(0);
                for(int i=0;i<d;i++){
                    auto w=b.options[i];
                    if(e.n==1){
                        int c=w[e.slot[0]];
                        e.h.push_back({i,c,Q});e.hi[c]=Q;
                    }else for(int a=0;a<e.n;a++){
                        int c=w[e.slot[a]],val=0;
                        for(int t=0;t<e.n;t++)if(w[e.slot[t]]==c){
                            if(t<a){val=0;break;}val+=Q;
                        }
                        if(val){
                            e.h.push_back({i,c,val});
                            e.hi[c]=max(e.hi[c],val);
                        }
                    }
                }
                e.q=e.hi;
                for(int c=0;c<20;c++)rank[e.r][c]+=e.q[c];
            }
        }
    }
    int bound(Rows &l){
        int sum=0;
        for(int r=0;r<n;r++)sum+=*max_element(rank[r].begin(),rank[r].end());
        for(auto &b:l){
            auto it=max_element(b.score.begin(),b.score.end());
            b.pick=it-b.score.begin();b.peak=*it;
            sum+=*it;
        }
        return sum;
    }
    void verify(const Rows &l,int u){
        verified++;
        Cost alt[48]={};
        int total=0;
        for(auto &b:l){
            int best=0;
            for(auto &e:b.edges)for(int c=0;c<20;c++){
                assert(e.q[c]>=0);alt[e.r][c]+=e.q[c];
            }
            for(int i=0;i<int(b.options.size());i++){
                int v=0;
                for(auto &e:b.edges){
                    assert(e.p[i]>=0);v+=e.p[i];
                    for(int j=0;j<e.n;j++){
                        int c=b.options[i][e.slot[j]],h=0;
                        for(int k=0;k<e.n;k++)h+=b.options[i][e.slot[k]]==c;
                        assert(e.p[i]+e.q[c]>=Q*h);
                    }
                }
                assert(v==b.score[i]);best=max(best,v);
            }
            assert(best==b.peak);total+=best;
        }
        for(int r=0;r<n;r++){
            assert(alt[r]==rank[r]);
            total+=*max_element(alt[r].begin(),alt[r].end());
        }
        assert(total==u);
    }
    void sweep(Rows &l,bool rev){
        for(int j=0;j<int(l.size());j++){
            auto &b=l[rev?l.size()-1-j:j];
            if(b.options.size()==1)continue;
            for(auto &e:b.edges){
                auto &A=rank[e.r];auto &B=b.score;
                int a=0,v=0;
                for(int c=0;c<20;c++){A[c]-=e.q[c];a=max(a,A[c]);}
                for(int i=0;i<int(B.size());i++){B[i]-=e.p[i];v=max(v,B[i]);e.p[i]=0;}
                // Tighten one edge without changing the others.
                Cost low={};
                int joint=a+v;
                for(auto z:e.h)low[z.c]=max(low[z.c],B[z.i]+z.val);
                for(int c=0;c<20;c++)joint=max(joint,low[c]+A[c]);
                int alpha=(joint+a-v)/2,beta=joint-alpha;
                for(int c=0;c<20;c++){
                    int lower=max(0,low[c]-beta),higher=min(e.hi[c],alpha-A[c]);
                    assert(lower<=higher);
                    e.q[c]=(lower+higher)/2;
                    A[c]+=e.q[c];
                }
                for(auto z:e.h)e.p[z.i]=max(e.p[z.i],z.val-e.q[z.c]);
                for(int i=0;i<int(B.size());i++)B[i]+=e.p[i];
            }
        }
    }
    void tryOrder(Rows &l){
        Cost counts[48]={};
        for(auto &b:l)for(auto &e:b.edges)
            for(int j=0;j<e.n;j++)counts[e.r][b.options[b.pick][e.slot[j]]]++;
        int z=0;
        for(int r=0;r<n;r++)z+=*max_element(counts[r].begin(),counts[r].end());
        if(z>target){
            int alt=0;
            for(int r=0;r<n;r++){
                V s;
                for(auto &b:l)for(auto &e:b.edges)if(e.r==r)
                    for(int j=0;j<e.n;j++)s.push_back(b.options[b.pick][e.slot[j]]);
                int best=0;
                for(int c:s)best=max(best,int(count(s.begin(),s.end(),c)));
                alt+=best;
            }
            assert(z==alt);target=z;leaves++;
        }
    }
};
void optimize(Rows &l,int nr){
    if(!(++trials%2048) && elapsed()>600){
        cout<<"UNKNOWN "<<required-target<<" "<<trials<<" "<<elapsed()<<endl;exit(0);
    }
    Sum sum;
    sum.initialize(l,nr);
    int u=sum.bound(l);
    for(int pass=0;pass<6&&u>=(target+1)*Q;pass++){
        sum.sweep(l,pass&1);
        int a=sum.bound(l);assert(a<=u);u=a;
    }
    sum.verify(l,u);
    if(u<(target+1)*Q)return;
    sum.tryOrder(l);
    if(u<(target+1)*Q)return;
    // An option losing more than all the available slack cannot improve.
    int idx=-1,split=-1,key=-1;
    double merit=-1;
    vector<pair<int,vector<const B*>>> saved;
    for(int i=0;i<int(l.size());i++){
        auto &b=l[i];int n=b.options.size();
        if(n==1)continue;
        int slack=u-(target+1)*Q;
        auto w=b.options[b.pick];
        if(*min_element(b.score.begin(),b.score.end())<b.peak-slack){
            saved.emplace_back(i,b.options);
            b.options.clear();
            for(int j=0;j<n;j++)if(b.score[j]+slack>=b.peak)b.options.push_back(saved.back().second[j]);
        }
        for(auto &e:b.edges)for(int j=0;j<e.n;j++){
            int p=e.slot[j],yes=0;
            for(auto v:b.options)yes+=v[p]==w[p];
            if(yes==int(b.options.size()))continue;
            double f=double(yes)/b.options.size();
            double a=f*(1-f)*b.edges.size()/log(1.+b.options.size());
            if(a>merit){merit=a;idx=i;split=p;key=w[p];}
        }
    }
    if(idx>=0){
        auto &v=l[idx].options;
        auto keep=v;
        for(int z:{1,0}){
            v.clear();
            for(auto w:keep)if((w[split]==key)==z)v.push_back(w);
            assert(v.size()&&v.size()<keep.size());
            optimize(l,nr);
        }
        v.swap(keep);
    }
    // With no varying positions left, tryOrder already evaluated them all.
    for(auto &a:saved)l[a.first].options.swap(a.second);
}
void solveOne(Dataset &data,int r,int p,Solver &s){
    Rows l;
    l.reserve(16);
    for(int i=data.idx[r][p];i<=data.idx[r][p+s.k-1];i++){
        auto &block=data.blocks[r][i];
        auto &b=l.emplace_back();
        b.edges.reserve(16);
        for(int j=max(p,block.p);j<min(p+s.k,block.e);j++)
            if(s.rank[j-p]>=0)b.add(s.rank[j-p],j-block.p);
        if(b.edges.empty()){l.pop_back();continue;}
        b.options.reserve(block.words.size());
        for(auto &w:block.words)b.options.push_back(w.data());
    }
    optimize(l,s.g.size());
}
int main(int argc,char **argv){
    Book b(0);Dataset d(b);auto panels=eyes();
    int test=0;
    for(int i=0;i<180;i++){
        V x(panels[i%9].begin(),panels[i%9].begin()+30);
        for(B &v:x)v%=13;
        bool ok=true;for(auto &g:group(x))if(g.size()>6)ok=false;
        if(!ok)continue;
        Solver s(x);
        auto l=build(b,i%50,i*17%700,30,s.g);
        int lim=1;for(auto &a:l)if(lim<30000)lim*=a.choices.size();
        if(lim>30000)continue;
        target=0;required=s.n;
        solveOne(d,i%50,i*17%700,s);
        Mask z[160];assert(brute(s.g,l,0,z)==s.n-target);test++;
    }
    cout<<"tiny "<<test<<endl;
    for(int arg=1;arg<argc;arg++){
        int i=stoi(argv[arg]);Solver s(panels.at(i));int k=s.k;
        required=s.n;target=0;trials=verified=leaves=0;
        vector<vector<pair<int,int>>> list(k+1);
        for(int r=0;r<50;r++)for(int p=0;p+k<=int(d.masks[r].size());p++){
            auto a=d.masks[r].data()+p;
            int lb=viaLetters(s.g,a);
            list[lb].emplace_back(r,p);
        }
        for(int lb=0;lb<required-target;lb++){
            for(auto [r,p]:list[lb])solveOne(d,r,p,s);
            assert(verified==trials);
            cout<<k<<" "<<lb<<" "<<required-target<<" "<<list[lb].size()<<" "<<trials<<" "<<leaves<<" "<<elapsed()<<endl;
        }
        cout<<"minimum "<<k<<" "<<required-target<<" "<<elapsed()<<endl;
    }
}
