// Use the same Hall inequalities and masks as the looser per-cell bound.
#define main initial_domains_main
#include "domains.cpp"
#undef main
struct Edge{
    int src,dst,left,right;
};
struct Graph{
    vector<int> row;
    vector<Edge> edges;
    int sink;
    Graph(vector<int> values,int w,bool backward):row(values){
        int n=row.size(),q=n/w,r=n%w;
        sink=(r+1)*(w-r+1)-1;
        if(!backward){
            for(int i=0;i<=r;++i)for(int j=0;j<=w-r;++j){
                int t=i*(q+1)+j*q;
                int u=i*(w-r+1)+j;
                if(i<r) edges.push_back({u,u+w-r+1,t,t+q+1});
                if(j<w-r) edges.push_back({u,u+1,t,t+q});
            }
        }else{
            // Peel from the right, numbering nodes by remaining count
            // and physical prefix length instead of long/short indices.
            map<int,int> prev={{n,0}};
            int nextid=1;
            for(int left=w-1;left>=0;--left){
                map<int,int> next;
                for(auto [end,id]:prev) for(int h:{q,q+1}){
                    int t=end-h;
                    if(t<q*left || t>(q+1)*left) continue;
                    if(!next.count(t)) next[t]=nextid++;
                    edges.push_back({id,next.at(t),t,end});
                }
                prev=next;
            }
            assert(nextid==sink+1 && prev.at(0)==sink);
        }
    }
    bool prune(array<M,83>& d,const M* arc,int a,int b,bool immediate,int* split=nullptr){
        int height[136]={};
        vector<char> seen(sink+1),finish(sink+1);
        vector<M> step(edges.size()),allowed(row.size());
        seen[0]=1;
        for(int i=0;i<(int)edges.size();++i){
            auto e=edges[i];
            if(!seen[e.src]) continue;
            M m=arc[(a*(e.right-e.left)+b*e.right)%83];
            for(int j=e.left;j<e.right;++j) if(!(m&d[row[j]])){
                m=0;break;
            }
            if(m){
                seen[e.dst]=1;
                step[i]=m;
            }
        }
        if(!seen[sink]) return false;
        finish[sink]=1;
        for(int i=(int)edges.size()-1;i>=0;--i){
            auto e=edges[i];
            if(!step[i] || !finish[e.dst]) continue;
            finish[e.src]=1;
            for(int j=e.left;j<e.right;++j){
                allowed[j]|=step[i];
                if(split) height[j]|=1<<((e.right-e.left)%2);
            }
        }
        assert(finish[0]);
        if(split) for(int j=0;j<(int)row.size();++j) if(height[j]==3){
            *split=j;
            break;
        }
        for(int i=0;i<(int)row.size();++i){
            int j=immediate?row.size()-i-1:i;
            d[row[j]]&=allowed[j];
            if(!d[row[j]]) return false;
        }
        return true;
    }
};
int test(vector<Graph>& graphs,const M* arc,int a,int b,bool reverse){
    array<M,83> d;
    d.fill(all);
    for(int i=1;i<=150;++i){
        auto before=d;
        for(auto& g:graphs) if(!g.prune(d,arc,a,b,reverse)) return i;
        if(check(d)!=3) return i;
        if(d==before) return 0;
    }
    return -1;
}
#ifndef SKIP_DRIVER
int main(){
    Board rows(9);
    for(auto& row:rows){
        int n;cin>>n;row.resize(n);
        for(int& v:row) cin>>v;
    }
    for(int w:{5,6,11,15,22,33}){
        vector<Graph> front,back;
        for(auto row:rows) front.emplace_back(row,w,false);
        for(auto it=rows.rbegin();it!=rows.rend();++it) back.emplace_back(*it,w,true);
        for(int size:{30,45}){
            M arc[83]={};
            for(int z=0;z<83;++z) for(int i=0;i<size;++i) arc[z]|=M(1)<<((i+z)%83);
            int excluded=0,fixed=0,caps=0,worst=0;
            for(int a=0;a<83;++a)for(int b=0;b<83;++b){
                int x=test(front,arc,a,b,false),y=test(back,arc,a,b,true);
                if(x>0 && y>0) ++excluded;
                else if(x==0 && y==0) ++fixed;
                else ++caps;
                worst=max({worst,x,y});
                if(a==(17*b+w)%83){
                    vector<Graph> left,right;
                    for(auto row:rows){
                        int n=row.size(),t=0;
                        for(int j=0;j<w;++j){
                            int h=n/w+(j<n%w),stop=t+h;
                            for(;t<stop;++t) row[t]=(17*(a*h+b*stop+t%size)+2)%83;
                        }
                        left.emplace_back(row,w,false);
                        right.emplace_back(row,w,true);
                    }
                    assert(!test(left,arc,a,b,false) && !test(right,arc,a,b,true));
                }
            }
            cout<<w<<" "<<size<<" "<<excluded<<" "<<fixed<<" "<<caps<<" "<<worst<<endl;
        }
    }
}
#endif
