// Greedy disjoint failing intervals. Forward search uses incremental conflicts.
// Reverse search builds a table of maximal words and joins them by distances.
#include "search.hpp"
#include <string>
struct StatsW {
    long long nodes=0,probes=0;
    void tick(){
        if(nodes>=5000000 || clock()>1500.*CLOCKS_PER_SEC)throw Cap();
        nodes++;
    }
};
struct Forward:StatsW{
    int n,m,best;
    Mask full;
    Panel deck,q,wire,path;
    Mask shift(Mask x,int r)const{return (x>> (n-r))|((x<<r)&full);}
    void physical(int h,int len){
        Mask T=0,ds=0;
        bool space=false;
        auto live=deck;
        for(int i=0;i<len;i++){
            int r=int(find(live.begin(),live.end(),wire[i])-live.begin());
            int d=path[i];
            assert(r<n && d>0 && d<n && (!i||r==h||path[i-1]==d));
            assert(!space||r!=h);
            space=(r==h);
            if(!space)T|=bit(r);
            ds|=bit(d);
            rotate(live.begin(),live.begin()+d,live.end());
        }
        for(int d=1;d<n;d++)if(ds&bit(d))assert(!(T&shift(T,d)));
    }
    void visit(int h,int start,int angle,Mask T,Mask bad,Mask speeds,Mask banned){
        tick();
        for(Mask opt=full&~(banned|1);opt && best<m;opt&=opt-1){
            probes++;
            int d=first(opt),u=angle;
            Mask bank=T,block=bad,ds=speeds,excluded=banned;
            if(!(ds&bit(d))){
                ds|=bit(d)|bit(n-d);
                block|=shift(T,d)|shift(T,n-d);
            }
            if(start){
                path[start-1]=d;
                u=(u+d)%n;
            }
            for(int i=start;i<m;i++){
                int x=(q[i]-u+n)%n;
                path[i]=d;
                if(x==h){
                    if(i==start && start)break; // empty word
                    if(i+1>best){physical(h,i+1);best=i+1;}
                    if(i+1<m && best<m)visit(h,i+1,u,bank,block,i?ds:0,excluded);
                    break;
                }
                if(block&bit(x))break;
                if(!(bank&bit(x))){
                    Mask diff=shift(bank,n-x);
                    excluded|=diff;
                    for(;diff;diff&=diff-1)excluded|=bit(n-first(diff));
                    bank|=bit(x);
                    block|=shift(ds,x);
                }
                if(i+1>best){physical(h,i+1);best=i+1;}
                u=(u+d)%n;
            }
            if(start==0 && q[0]==h)break; // incoming d never used
        }
    }
    int longest(const Panel &B,const Panel &w){
        deck=B;wire=w;n=B.size();m=w.size();
        q.clear();
        for(int g:w)q.push_back(int(find(B.begin(),B.end(),g)-B.begin()));
        best=0;path.resize(m);full=bit(n)-1;
        for(int h=0;h<n && best<m;h++)visit(h,0,0,0,0,0,0);
        return best;
    }
};
struct Reverse:StatsW{
    // h is always at origin. Each unanchored word fixes h if it ends at a space.
    // If there is no space, choose any unused reader as h.
    struct Arc{int end,d;Mask T,gaps;};
    int n,m;
    Panel q;
    vector<vector<Arc>> words;
    int mag(int i,int j=0)const{int v=abs(i-j);return min(v,n-v);}
    Mask dist(Mask T,int x)const{
        Mask gaps=0;
        for(;T;T&=T-1)gaps|=bit(mag(first(T),x));
        return gaps;
    }
    bool path(int p,Mask T,Mask gaps,Mask ds){
        tick();
        for(auto &a:words[p]){
            probes++;
            Mask active=ds|bit(a.d);
            Mask g=gaps|a.gaps;
            if(active&g)continue;
            for(Mask added=a.T&~T;added && !(active&g);added&=added-1)
                g|=dist(T,first(added));
            if(active&g)continue;
            if(a.end>=m-1 || path(a.end,T|a.T,g,active))return true;
        }
        return false;
    }
    bool accepts(const Panel &B,const Panel &w){
        n=B.size();m=w.size();
        q.resize(m);
        Panel pos(n);
        for(int i=0;i<n;i++)pos[B[i]]=i;
        for(int i=0;i<m;i++)q[i]=pos[w[m-1-i]];
        words.assign(m,{});
        for(int p=0;p<m;p++){
            for(int d=1;d<n;d++){
                probes++;
                Arc a{m,mag(d),0,0};
                for(int t=p+1;t<m;t++){
                    int x=(q[t]-q[p]-d*(t-p))%n;
                    if(x<0)x+=n;
                    if(!x){a.end=t;break;}
                    a.gaps|=dist(a.T,x);
                    a.T|=bit(x);
                    if(a.gaps&bit(a.d))break;
                }
                if(a.end>p+1 && !(a.gaps&bit(a.d)))words[p].push_back(a);
            }
        }
        if(m==1 || path(0,0,0,0))return true; // separator first
        for(int d=1;d<n;d++){
            Mask T=0,gaps=0;
            for(int i=0;i<m;i++){
                probes++;
                int x=((q[i]-i*d)%n+n)%n;
                if(i && !(T&bit(x))){
                    // Last symbol may be a separator, otherwise continue from it.
                    if(i+1==m)return true;
                    Mask relative=(T>>x)|((T& (bit(x)-1))<<(n-x));
                    if(path(i,relative,gaps,bit(mag(d))))return true;
                }
                gaps|=dist(T,x);
                if(gaps&bit(mag(d)))break;
                T|=bit(x);
                if(i+1==m)return true;
            }
        }
        return false;
    }
};
#ifndef WINDOW_LIBRARY
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int n,k;
    while(cin>>n>>k){
        Panel deck(n);
        for(int &x:deck)cin>>x;
        Forward a;Reverse b;
        cout<<"[";
        for(int p=0;p<k;p++){
            int m;cin>>m;Panel msg(m);
            for(int &x:msg)cin>>x;
            if(p)cout<<",";
            cout<<"[";
            for(int start=0;start<m;){
                try{
                    int L=a.longest(deck,Panel(msg.begin()+start,msg.end()));
                    bool end=(start+L==m);
                    assert(b.accepts(deck,Panel(msg.begin()+start,msg.begin()+start+L)));
                    if(!end)assert(!b.accepts(deck,Panel(msg.begin()+start,msg.begin()+start+L+1)));
                    if(start)cout<<",";
                    cout<<(end?-L:L+1);
                    start+=L+1;
                }catch(Cap&){
                    if(start)cout<<",";
                    cout<<0;break;
                }
            }
            cout<<"]";
        }
        cout<<",["<<a.nodes<<","<<a.probes<<","<<b.nodes<<","<<b.probes<<"]]\n";
    }
}
#endif
