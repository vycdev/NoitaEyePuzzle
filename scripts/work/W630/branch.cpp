#define SKIP_DRIVER
#include "reach.cpp"
using Clock=chrono::steady_clock;
struct Tree{
    vector<Graph> graphs;
    bool reverse;
    M arc[83]={};
    int a,b,nodes;
    Tree(const Board& rows,int w,bool r):reverse(r){
        for(int z=0;z<83;++z) for(int j=0;j<45;++j) arc[z]|=M(1)<<((z+j)%83);
        vector<pair<long long,int>> priority;
        for(int i=0;i<9;++i){
            long long words=1;
            for(int j=1;j<=int(rows[i].size())%w;++j) words=words*(w-j+1)/j;
            priority.emplace_back(words,i);
        }
        sort(priority.begin(),priority.end());
        for(auto [num,i]:priority) graphs.emplace_back(rows[i],w,reverse);
    }
    int visit(array<M,83> d,int cap){
        if(++nodes>cap) return -1;
        for(int pass=1;pass<=150;++pass){
            auto old=d;
            int split[9];
            fill(split,split+9,-1);
            for(int j=0;j<9;++j){
                int i=reverse?8-j:j;
                if(!graphs[i].prune(d,arc,a,b,reverse,&split[i])) return 1;
            }
            if(check(d)!=3) return 1;
            if(old==d){
                if(cap==1) return 0;
                for(int i=0;i<9;++i) if(split[i]>=0){
                    auto& edges=graphs[i].edges;
                    auto original=edges;
                    for(int z=0;z<2;++z){
                        edges.clear();
                        for(auto e:original) if(split[i]<e.left || split[i]>=e.right ||
                                (e.right-e.left)%2==(z^reverse)) edges.push_back(e);
                        int status=visit(d,cap);
                        if(status!=1){
                            edges=original;
                            return status;
                        }
                    }
                    edges=original;
                    return 1;
                }
                return 0;
            }
        }
        return -1;
    }
    int test(int x,int y,int cap){
        a=x;b=y;nodes=0;
        array<M,83> d;d.fill(all);
        return visit(d,cap);
    }
};
int main(){
    auto start=Clock::now();
    Board rows(9);
    for(auto& row:rows){
        int n;cin>>n;row.resize(n);
        for(int& v:row) cin>>v;
    }
    for(int w:{6,11,22,33}){
        Tree f(rows,w,false),r(rows,w,true);
        int root=0,closed=0,left=0,caps=0;
        long long calls=0;
        for(int code=0;code<6889;++code){
            int a=code/83,b=code%83;
            if((83-a)%83*83+(83-b)%83<code) continue;
            if(a==(17*b+w)%83){
                Board plant=rows;
                for(auto& row:plant){
                    int n=row.size(),p=0;
                    for(int j=0;j<w;++j){
                        int h=n/w+(j<n%w),stop=p+h;
                        for(;p<stop;++p) row[p]=(7*(a*h+b*stop+p%45)+2)%83;
                    }
                }
                assert(!Tree(plant,w,false).test(a,b,1) && !Tree(plant,w,true).test(a,b,1));
            }
            if(Clock::now()-start>chrono::seconds(750)) break;
            int mult=code?2:1;
            if(f.test(a,b,1)==1 && r.test(a,b,1)==1){root+=mult;continue;}
            int x=f.test(a,b,500),y=r.test(a,b,500);
            calls+=f.nodes+r.nodes;
            if(x==1 && y==1) closed+=mult;
            else if(!x && !y) left+=mult;
            else caps+=mult;
        }
        cout<<w<<" "<<root<<" "<<closed<<" "<<left<<" "<<caps<<" "<<6889-root-closed-left-caps<<" "<<calls<<endl;
    }
}
