// Each free site has even (left) and odd (right) incident stubs.
// A random perfect matching within each label sets the traversal order.
struct Trail{
    Vec pos,links;
    vector<Vec> groups;
    vector<pair<int,int>> edges;
    int j;
    vector<pair<int,int>> unorderedEdges(const Vec& v){
        vector<pair<int,int>> c;
        for(int i=1;i<int(pos.size());i++)c.push_back(minmax(v[pos[i-1]],v[pos[i]]));
        sort(c.begin(),c.end());
        return c;
    }
    Trail(const Vec& ix,int panel):pos(ix),links(ix.size()*2),j(panel){
        map<int,Vec> g;
        for(int t=0;t<int(links.size());t++){
            g[src[j][pos[t/2]]].push_back(t);
            links[t]=t^1;
        }
        for(const auto& row:g)if(row.second.size()>2)groups.push_back(row.second);
        edges=unorderedEdges(src[j]);
    }
    void draw(Vec& v,R& r,bool flip){
        for(int t=0;t<100000;t++){
            for(auto& g:groups){
                shuffle(g.begin(),g.end(),r);
                for(size_t a=0;a<g.size();a+=2){
                    links[g[a]]=g[a+1];
                    links[g[a+1]]=g[a];
                }
            }
            int u=0,i=0;
            while(true){
                v[pos[i++]]=src[j][pos[u/2]];
                int w=links[u];
                if(w==int(links.size())-1)break;
                u=w%2?w+1:w-1;
            }
            if(i!=int(pos.size()))continue;
            int a=pos.front(),b=pos.back();
            if(src[j][a]!=v[a]||src[j][b]!=v[b])throw runtime_error("wrong endpoints");
            if(flip&&v[a]!=v[b]&&(r()&1))reverse(v.begin()+a,v.begin()+b+1);
            if(edges!=unorderedEdges(v))throw runtime_error("edge mismatch");
            return;
        }
        throw runtime_error("trail cap");
    }
};
array<vector<Trail>,9> trails;
