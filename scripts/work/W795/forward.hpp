// Second traversal. Simulate both picks at every draw cut, keep the full set of possible draws.
namespace timed {
using Draw=uint64_t;
struct Rational {
    int a,b;
    bool operator<(const Rational& x)const{return a*x.b < b*x.a;}
};
struct Table {
    Draw win[82][82];
#ifdef EXCEPTION
    Draw special[82][82],second[82][82];
#endif
    int n;
    Draw full;
    void build(const std::vector<int>& book,char mode){
        n=book.size();
        std::set<Rational> left{{0,1}};
        int count[83]={};
        for(int x:book)++count[x];
        for(int m:count)for(int j=1;j<m;j++){
            if(mode!='R')left.insert({j,m});
            if(mode!='F')left.insert({2*j-1,2*m-2});
        }
        assert(left.size()<64);full=(Draw(1)<<left.size())-1;
        Draw picks[16][16]={};
        Draw token=1;
        for(auto point:left){
            int a=point.a,b=point.b;
            for(int m=1;m<=*std::max_element(count,count+83);m++){
                if(mode!='R')picks[m][m*a/b]|=token;
                if(mode!='F')picks[m][(2*(m-1)*a+b)/(2*b)]|=token;
            }
            token<<=1;
        }
        auto rotated=book;
        for(int a=0;a<n;a++){
            int seen[83]={};
            for(int y=0;y<n;y++){
                int c=rotated[y];
#ifdef EXCEPTION
                int o=seen[c]++;
                win[y][a]=(count[c]==exceptSize || count[c]==otherSize)?full:picks[count[c]][o];
                if(otherSize)second[y][a]=count[c]==otherSize?Draw(1)<<o:((Draw(1)<<otherSize)-1);
                special[y][a]=count[c]==exceptSize?Draw(1)<<o:((Draw(1)<<exceptSize)-1);
#else
                win[y][a]=picks[count[c]][seen[c]++];
#endif
            }
            std::rotate(rotated.begin(),rotated.begin()+1,rotated.end());
        }
    }
};
struct Values {
    int length;
    uint8_t list[82];
};
struct Item {
    int g,t;
    std::vector<int> ys;
};
struct Layout {
    int k,T=0;
    std::vector<Item> links;
    std::vector<int> rows[83],clocks[480],multi;
    Layout(int k0,const Events& ev):k(k0){
        std::map<std::pair<int,int>,std::vector<int>> groups;
        for(auto [g,y,t]:ev){groups[{g,t}].push_back(y);T=std::max(T,t+1);}
        assert(T<=160);
        for(auto& p:groups){
            auto [g,t]=p.first;
            int id=links.size();
            links.push_back({g,t,p.second});
            rows[g].push_back(id);clocks[t].push_back(id);
            if(p.second.size()>1)multi.push_back(id);
#ifdef EXCEPTION
            rows[g].push_back(id+1);clocks[t+160].push_back(id+1);
            links.push_back({g,t+160,p.second});
            if(p.second.size()>1)multi.push_back(id+1);
#ifdef TWO
            rows[g].push_back(id+2);clocks[t+320].push_back(id+2);
            links.push_back({g,t+320,p.second});
            if(p.second.size()>1)multi.push_back(id+2);
#endif
#endif
        }
        sort(multi.begin(),multi.end(),[&](int a,int b){return links[a].ys.size()>links[b].ys.size();});
    }
    const Table *p;
    using Sets=std::array<Values,83>;
    using Tape=std::array<Draw,480>;
    int nodes=0;
    Draw bin(const Item& e,int a)const{
        auto& ys=e.ys;
#ifdef EXCEPTION
        if(e.t>=320){
            Draw v=p->second[ys[0]][a];
            for(size_t j=1;j<ys.size();j++)v&=p->second[ys[j]][a];
            return v;
        }
        if(e.t>=160){
            Draw v=p->special[ys[0]][a];
            for(size_t j=1;j<ys.size();j++)v&=p->special[ys[j]][a];
            return v;
        }
#endif
        Draw u=p->win[ys[0]][a];
        for(size_t j=1;j<ys.size();j++)u&=p->win[ys[j]][a];
        return u;
    }
    bool search(Sets& d,Tape& draws,int last){
#ifdef EXCEPTION
        if((++nodes&15)==0)checkcap();
#else
        if((++nodes&255)==0)checkcap();
#endif
        // Queue variables, alternating updated draw sets and updated lists of turns.
        int stack[564],nq=0;
        bool active[564]={};
        auto push=[&](int x){
            if(!active[x]){stack[nq++]=x;active[x]=true;}
        };
        if(last<0){
            for(int i=0;i<k;i++)push(i);
            std::sort(stack,stack+nq,[&](int x,int y){return d[x].length>d[y].length;});
        }else push(last);
        while(nq){
            int i=stack[--nq];active[i]=false;
            if(i<k){
                auto& v=d[i];
                for(int id:rows[i]){
                    const auto& e=links[id];
                    Draw& old=draws[e.t];
                    Draw u=0;
                    for(int j=0;j<v.length;j++){
                        u|=bin(e,v.list[j]);
                        if((u&old)==old)break;
                    }
                    if((old&u)!=old){
                        old&=u;
                        if(!old)return false;
                        push(k+e.t);
                    }
                }
            }else{
                Draw u=draws[i-k];
                for(int id:clocks[i-k]){
                    const auto& e=links[id];auto& v=d[e.g];
                    int keep=0;
                    for(int j=0;j<v.length;j++){
                        int a=v.list[j];
                        if(bin(e,a)&u)v.list[keep++]=a;
                    }
                    if(!keep)return false;
                    if(keep<v.length){v.length=keep;push(e.g);}
                }
            }
        }
        int g=-1;
        for(int j=k-1;j>=0;j--)if(d[j].length>1 && (g<0 || d[j].length<d[g].length))g=j;
        if(g<0){for(int i=0;i<k;i++)witness[i]=d[i].list[0];return true;}
        for(int j=d[g].length-1;j>=0;j--){
            Sets next=d;Tape other=draws;
            next[g].length=1;next[g].list[0]=d[g].list[j];
            if(search(next,other,g))return true;
        }
        return false;
    }
    int solve(const Table& tab){
        p=&tab;nodes=0;
        Values initial{};initial.length=p->n;
        std::iota(initial.list,initial.list+p->n,0);
        Sets d;d.fill(initial);
        Tape draws;draws.fill(p->full);
#ifdef EXCEPTION
        for(int i=160;i<320;i++)draws[i]=(Draw(1)<<exceptSize)-1;
        if(otherSize)for(int i=320;i<480;i++)draws[i]=(Draw(1)<<otherSize)-1;
#endif
        for(int id:multi){
            const auto& e=links[id];auto& v=d[e.g];
            int keep=0;
            for(int j=0;j<v.length;j++){
                int a=v.list[j];
                if(bin(e,a))v.list[keep++]=a;
            }
            if(!keep)return 0;
            v.length=keep;
        }
        if(search(d,draws,-1))return 3;
        return nodes==1?1:2;
    }
};
}
