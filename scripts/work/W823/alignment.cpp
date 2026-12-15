#include "streams.hpp"
#include <cstring>
// The target is n clocks. The source must begin at the named offset,
// but need not consume exactly n letters. d = source minus clock.
constexpr int K=4;
struct Alignment{
    struct Pair{Bits old,newer;};
    const Observation &z;
    int n,e;
    bool reverse;
    const U *w;
    int size;
    Timer timer;
    I nodes=0,prunes=0,matches=0;
    vector<Pair> links[64][64];
    Bits poses[64][82]{},prior[64][64]{},later[64][64]{};
    int back[K+1][2*K+1];
    Bits active[64];
    int last[30];
    Alignment(const Observation &z,int e,bool rev,Timer timer)
      :z(z),n(z.n),e(e),reverse(rev),timer(timer){
        assert(e<=K);
        fill(last,last+30,-1);
        for(int i=0;i<n;++i)for(int a=0;a<=i;++a)
            poses[i][z.x[i][a]]|=bit(a);
        for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){
            if(!reverse){
                for(int a=0;a<=i;a++)for(int b=a;b<=a+j-i;b++){
                    if(z.x[i][a]!=z.x[j][b])continue;
                    links[i][j].push_back({bit(a),bit(b)});
                    prior[i][j]|=bit(a);
                    later[i][j]|=bit(b);
                }
            }else{
                for(int b=0;b<=j;b++){
                    Bits left=poses[i][z.x[j][b]] & through(b) & (~Bits(0)<<max(0,b-j+i));
                    if(left){
                        prior[i][j]|=left;
                        later[i][j]|=bit(b);
                    }
                }
            }
        }
    }
    // A uses all reachable predecessor/successor edges at a repeat.
    Bits by_edges(int i,int j,Bits reachable,Bits proposed)const{
        if(!(later[i][j]&proposed) || !(prior[i][j]&reachable))return 0;
        Bits yes=0;
        for(auto p:links[i][j])if(reachable&p.old)yes|=p.newer;
        return yes&proposed;
    }
    // B intersects each possible new count with the old column's
    // occurrence mask on the required temporal interval.
    Bits by_columns(int i,int j,Bits reachable,Bits proposed)const{
        reachable&=prior[i][j];
        if(!reachable)return 0;
        Bits ans=0;
        for(Bits work=proposed&later[i][j];work;work&=work-1){
            int b=__builtin_ctzll(work);
            Bits allowed=through(b)&(~Bits(0)<<max(0,b-j+i));
            if(poses[i][z.x[j][b]]&allowed&reachable)ans|=bit(b);
        }
        return ans;
    }
    // Lower bound on the earliest suffix start. At each discontinuity
    // forget earlier letters and allow any count compatible with clock t.
    int suffix(int end,int d)const{
        int next[30];fill(next,next+30,-1);
        Bits m=~Bits(0);
        for(int i=end-1;i>=0;i--){
            if(i+d<0||i+d>=size)return i+1;
            int c=w[i+d],j=next[c];
            next[c]=i;
            m=(m|(m>>1))&through(i);
            if(j>=0){
                m&=prior[i][j];
                if(!m)return i+1;
            }
        }
        return 0;
    }
    void bounds_a(){
        for(int r=0;r<e;r++)for(int d=r-e;d<=e-r;d++){
            int t=n;
            if(r>0){
                auto prev=back[r-1]+K;
                t=max(0,min({prev[d+1],prev[d]-1,prev[d-1]-1}));
            }
            back[r][d+K]=suffix(t,d);
        }
    }
    // For B allow a whole gap. A gap of price g changing d to h
    // consumes g-max(0,h-d) target cells. Use earlier reachable
    // counts when scanning a candidate uninterrupted run backwards.
    void bounds_b(){
        for(int r=0;r<e;r++)for(int d=r-e;d<=e-r;d++){
            int end=n;
            for(int g=1;g<=r;g++)for(int h=d-g;h<=d+g;h++)
                end=min(end,back[r-g][K+h]-g+max(0,h-d));
            int next[30];fill(next,next+30,-1);
            Bits allowed[64],m=~Bits(0);
            int i=end-1;
            for(;i>=0;i--){
                if(i+d<0||i+d>=size)break;
                int c=w[i+d],j=next[c];
                next[c]=i;
                m=(m|(m>>1))&through(i);
                if(j>=0){
                    Bits feasible=0;
                    for(Bits choices=m&prior[i][j];choices;choices&=choices-1){
                        int a=__builtin_ctzll(choices);
                        Bits span=through(a+j-i)&(~Bits(0)<<a);
                        if(poses[j][z.x[i][a]]&allowed[j]&span)feasible|=bit(a);
                    }
                    m=feasible;
                    if(!m)break;
                }
                allowed[i]=m;
            }
            back[r][K+d]=max(0,i+1);
        }
    }
    bool edits(int t,int p,int r,Bits m){
        if((++nodes&1048575)==0)timer.check();
        if(t+r>=n)return true; // can insert the entire tail
        if(p+n-t>size+r)return false;
        int d=p-t;
        Bits expanded=m|(m<<1);
        if(p<size){
            int c=w[p],i=last[c];
            Bits valid=i<0?m:by_edges(i,t,active[i],m);
            if(valid){
                matches++;
                last[c]=t;active[t]=valid;
                bool ok=edits(t+1,p+1,r,valid|(valid<<1));
                last[c]=i;
                if(ok)return true;
            }
        }
        if(!r)return false;
        auto low=back[r-1]+K;
        if(t+1>=low[d-1]){
            if(edits(t+1,p,r-1,expanded))return true;
        }else ++prunes;
        if(p<size){
            if(t+1>=low[d]){
                if(edits(t+1,p+1,r-1,expanded))return true;
            }else ++prunes;
            if(t>=low[d+1]){
                if(edits(t,p+1,r-1,m))return true;
            }else ++prunes;
        }
        return false;
    }
    bool gaps(int t,int p,int r,Bits m){
        if((++nodes&1048575)==0)timer.check();
        if(n-t<=r)return true;
        if(size-p<n-t-r)return false;
        // Next retained input i and output j. Skipped letters are
        // unconstrained. Any such gap can be paid by max(i-p,j-t).
        for(int j=t;j<=t+r;j++,m|=m<<1){
            for(int i=p;i<=min(p+r,size-1);i++){
                int left=r-max(i-p,j-t);
                if(left<e && j<back[left][K+i-j]){prunes++;continue;}
                int c=w[i],u=last[c];
                Bits valid=u<0?m:by_columns(u,j,active[u],m);
                if(!valid)continue;
                matches++;
                last[c]=j;active[j]=valid;
                bool ok=gaps(j+1,i+1,left,valid|(valid<<1));
                last[c]=u;
                if(ok)return true;
            }
        }
        return false;
    }
    bool run(const U *s,int length){
        w=s;size=min(length,n+e);
        if(reverse){bounds_b();return gaps(0,0,e,1);}
        bounds_a();return edits(0,0,e,1);
    }
};
int main(int argc,char **argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc==3);
    Timer tm{535};bool rev=string(argv[1])=="B";
    ofstream log(argv[2],ios::binary);
    map<int,Stream> streams;
    int size,num,ncells,n;
    while(cin>>size>>num>>ncells>>n){
        Text book(size);vector<int> idx(num);
        for(auto &c:book){int v;cin>>v;c=v;}
        for(auto &i:idx){cin>>i;assert(i<size);}
        while(ncells--){
            string tag;int stop,dir,e;
            cin>>tag>>stop>>dir>>e;
            Text y(n);
            for(auto &v:y){int c;cin>>c;v=c;}
            assert(cin && n<=64);
            streams.try_emplace(stop,rev,stop,64);
            cout<<tag;
            Observation z(streams.at(stop),dir,y);
            Alignment rule(z,e,rev,tm);
            int count=0;
            for(int i:idx){
                bool ok=rule.run(book.data()+i,size-i);
                count+=ok;log.put(ok);
            }
            cout<<' '<<num<<' '<<count<<' '<<rule.nodes<<' '<<rule.matches<<' '<<rule.prunes<<' '<<seconds()<<endl;
            tm.check();
        }
    }
    assert(cin.eof()&&log);
}
