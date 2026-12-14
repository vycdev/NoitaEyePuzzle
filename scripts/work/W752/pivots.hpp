// Independent directed-domain matrix. Keep one dirty flag per spoke
// at each pivot. Both directions are stored explicitly. Initial edges
// come only from the physical sweep, and no search matrix is imported.
bool sparse=false;
List ids;
vector<Cycle> mat;
U supports(U a,U b,U target)const{
    if(sizeOf(b)>sizeOf(a))swap(a,b);
    U out=0;
    while(b && (target&~out)){
        int d=last(b);
        out|=((a>>(K+1-d))|(a<<d))&full;
        b^=U(1)<<d;
    }
    return out;
}
bool pivots(bool& changed){
    if(ids.empty()){
        bool active[166]={};
        for(auto& e:edges){
            for(auto& a:grid[e.source].a)active[a.reader]=true;
            for(auto& b:grid[e.goal].a)active[83+b.reader]=true;
        }
        for(int i=0;i<166;i++)if(active[i])ids.push_back(i);
        mat.assign(ids.size(),Cycle(ids.size(),full));
    }
    int n=ids.size();
    assert(n<=75);
    U dirty[75]={},present[75]={};
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){
        if(ids[i]<83 && ids[j]>=83){
            auto u=counts[83*ids[i]+ids[j]-83];
            if(u!=mat[i][j]){
                assert(!(u&~mat[i][j]));
                mat[i][j]=u;mat[j][i]=reverse(u);
                dirty[i]|=U(1)<<j;dirty[j]|=U(1)<<i;
            }
        }
        if(mat[i][j]!=full){
            present[i]|=U(1)<<j;present[j]|=U(1)<<i;
        }
    }
    bool more;
    do{
        more=false;
        for(int k=0;k<n;k++){
            U done=0;
            for(U set=dirty[k];set;set&=set-1){
                int i=first(set);
                done|=U(1)<<i;
                auto u=mat[i][k];
                int n1=sizeOf(u);
                for(U neighbors=present[k]&~done;neighbors;neighbors&=neighbors-1){
                    int j=first(neighbors);
                    auto v=mat[k][j];
                    if(n1+sizeOf(v)>K+1)continue;
                    paths++;
                    U z=mat[i][j]&supports(u,v,mat[i][j]);
                    if(!z)return false;
                    if(z!=mat[i][j]){
                        mat[i][j]=z;mat[j][i]=reverse(z);
                        dirty[i]|=U(1)<<j;dirty[j]|=U(1)<<i;
                        present[i]|=U(1)<<j;present[j]|=U(1)<<i;
                        more=true;
                    }
                }
            }
            dirty[k]=0;
        }
    }while(more);
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)if(ids[i]<83 && ids[j]>=83){
        auto& d=counts[83*ids[i]+ids[j]-83];
        if(d!=mat[i][j]){d=mat[i][j];changed=true;}
    }
    return true;
}
