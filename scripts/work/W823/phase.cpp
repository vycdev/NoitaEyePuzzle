#include "streams.hpp"
#include <cstring>
// Scan a block of 64 initial counts in parallel. At most 63 additional
// draws fit, so 128 bits suffice with no loss across a word boundary.
using Span=__uint128_t;
Span expand(Span w,int d){
    for(int k=1;d>=k;k*=2){
        w|=w<<k;
        d-=k;
    }
    return d ? w|(w<<d) : w;
}
struct Step{
    uint16_t edge;
    U gap;
    bool operator<(const Step &s)const{return edge<s.edge;}
};
struct Code{
    int off,len;
    Step v[64];
};
struct Node8{
    int lo,hi,skip;
    Step step;
    int depth;
};
struct Prefixes{
    vector<Code> words;
    vector<Node8> tree;
    int n;
    Prefixes(const Text &book,const vector<int>&idx,int n,bool rev):words(idx.size()),n(n){
        int l=0;
        for(int p:idx){
            auto &w=words[l++];
            w.off=p;w.len=0;
            int last[30],at=0;
            fill(last,last+30,-1);
            for(int j=0;j<n;j++){
                int c=book[p+(rev?n-1-j:j)];
                if(last[c]>=0){
                    w.v[w.len++]={uint16_t(64*j+last[c]),U(j-at)};
                    at=j;
                }
                last[c]=j;
            }
        }
        sort(words.begin(),words.end(),[](auto &a,auto &b){
            return lexicographical_compare(a.v,a.v+a.len,b.v,b.v+b.len);
        });
        make(0,words.size(),0);
    }
    void make(int lo,int hi,int depth){
        for(int left=lo;left<hi;){
            const auto &w=words[left];
            Step step=depth==w.len?Step{0,0}:w.v[depth];
            int right=left+1;
            if(step.edge)while(right<hi&&words[right].len>depth&&
                              words[right].v[depth].edge==step.edge)right++;
            int here=tree.size();
            tree.push_back({left,right,0,step,depth});
            if(step.edge && right-left>3)make(left,right,depth+1);
            tree[here].skip=tree.size();
            left=right;
        }
    }
};
struct Phase {
    int n,hi,top,blocks,limit;
    bool rev;
    const Text &book;
    const Prefixes &prefix;
    Timer timer;
    vector<U> x[64];
    // M[t,i,q] permits a count q at visit t if there is at least
    // one count q-(t-i)..q at visit i with the same column.
    vector<Bits> masks;
    I probes=0,updates=0,residual=0,dfs=0,supported=0;
    Phase(const Stream &q,int ori,const Text &y,int hi,bool rev,const Text &book,const Prefixes &tr,Timer tm)
        : n(y.size()),hi(hi),top(hi+n-1),blocks((top+64)/64),
          limit(rev?top:hi),rev(rev),book(book),prefix(tr),timer(tm),masks((blocks+1)*4096){
        for(int t=0;t<n;t++){
            x[t].resize(top+1);
            for(int a=0;a<=top;a++){
                int j=rev?n-1-t:t;
                int k=81*j+(rev?top-a:a);
                x[t][a]=(ori?q.list:q.inv)[k][y[j]];
            }
        }
        bool needed[4096]={};
        for(auto &w:tr.words)for(int j=0;j<w.len;j++)needed[w.v[j].edge]=true;
        if(!rev){
            for(int i=0;i<n;i++)for(int t=i+1;t<n;t++){
                if(!needed[t*64+i])continue;
                int last[82];fill(last,last+82,-1000);
                int edge=t*64+i;
                for(int a=0;a<=top;a++){
                    last[x[i][a]]=a;
                    if(last[x[t][a]]>=a-(t-i))masks[4096*(a>>6)+edge]|=bit(a&63);
                }
            }
        }else{
            // Reverse coordinates are top minus the actual count.
            // Keep the entire rolling set of preceding positions.
            for(int t=1;t<n;t++)for(int i=0;i<t;i++){
                if(!needed[t*64+i])continue;
                Bits pos[82]={};
                const int d=t-i;
                for(int block=0;block<blocks;block++){
                    Bits row=0;
                    for(int a=64*block;a<=min(top,64*block+63);a++){
                        if(a>d)pos[x[i][a-d-1]]&=~bit((a-d-1)&63);
                        pos[x[i][a]]|=bit(a&63);
                        if(pos[x[t][a]])row|=bit(a&63);
                    }
                    masks[4096*block+64*t+i]=row;
                }
            }
        }
    }
    int seen[30];
    bool exact(const U *w,int t,int count){
        if((++dfs&1048575)==0)timer.check();
        if(count>top)return false;
        if(t==n)return !rev || top-count<=hi;
        int c=w[rev?n-1-t:t],v=x[t][count];
        int old=seen[c];
        if(old>=0&&old!=v)return false;
        seen[c]=v;
        bool ok=exact(w,t+1,count)||(t+1<n&&exact(w,t+1,count+1));
        seen[c]=old;
        return ok;
    }
    void finish(int start,int p){
        ++residual;
        fill(seen,seen+30,-1);
        for(int a=start;a<=min(start+63,limit);a++)
            if(exact(&book[p],0,a)){++supported;return;}
    }
    void run(){
        const auto &nodes=prefix.tree;
        const auto &words=prefix.words;
        Span stack[65],mask[4096];
        mask[0]=~Span(0);
        for(int b=0;b*64<=limit;b++){
            if((b&31)==0)timer.check();
            for(int j=1;j<4096;j++)mask[j]=masks[b*4096+j]|(Span(masks[(b+1)*4096+j])<<64);
            stack[0]=through(min(63,limit-b*64));
            for(int k=0;k<int(nodes.size());){
                auto &node=nodes[k];
                Step s=node.step;
                probes++;
                Span next=expand(stack[node.depth],s.gap)&mask[s.edge];
                if(!next){k=node.skip;continue;}
                if(node.skip>k+1){
                    stack[node.depth+1]=next;
                }else for(int r=node.lo;r<node.hi;r++){
                    auto &w=words[r];
                    Span avail=next;
                    for(int u=node.depth+1;u<w.len && avail;u++){
                        auto e=w.v[u];updates++;
                        avail=expand(avail,e.gap)&mask[e.edge];
                    }
                    if(avail)finish(b*64,w.off);
                }
                k++;
            }
        }
        cout<<' '<<limit/64+1<<' '<<probes<<' '<<updates<<' '<<residual<<' '<<dfs<<' '<<supported<<' '<<seconds()<<endl;
    }
};
int main(int argc,char **argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc==2);
    Timer timer{495};bool rev=string(argv[1])=="B";
    int size,num,ncells,n;
    map<I,Stream> streams;
    while(cin>>size>>num>>ncells>>n){
        Text book(size);vector<int> idx(num);
        for(auto &c:book){int v;cin>>v;c=v;}
        for(auto &i:idx){cin>>i;assert(i+n<=size);}
        Prefixes tr(book,idx,n,rev);
        while(ncells--){
            string tag;int stop,dir,hi;
            cin>>tag>>stop>>dir>>hi;
            Text y(n);
            for(auto &v:y){int c;cin>>c;v=c;}
            assert(cin && hi<=131072);
            streams.try_emplace(stop,rev,stop,1664);
            cout<<tag;
            Phase pass(streams.at(stop),dir,y,hi,rev,book,tr,timer);
            pass.run();
        }
    }
    assert(cin.eof());
}
