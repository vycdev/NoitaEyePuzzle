#define W618_LIBRARY
#include "split.cpp"
#include <fstream>
struct Verse{
    Row x;int start,n,d=0;
    int id[32];Set alphabet=0;
    Verse(Row y,int pos):x(y),start(pos),n(y.size()){
        for(int v:x)alphabet|=1u<<v;
        for(Set z=alphabet;z;z&=z-1)id[__builtin_ctz(z)]=d++;
        assert(d<=20);
    }
    bool update(const Row& q,int s,Set* domain,bool& change) const{
        int off=start-s,u=max(0,-off),v=min(n,int(q.size())-off);
        Set support[83]={};bool any=false;
        int idx[40],first[83],prev[40];fill_n(first,83,-1);
        for(int t=u;t<v;t++){
            int h=q[t+off];prev[t]=first[h];first[h]=t;
        }
#ifdef CHECK
        // Explicit index lists in both directions. Compare every earlier pair.
        for(Set mask=alphabet;;mask=(mask-1)&alphabet){
            int a[2][40],length[2]={};
            for(int j=0;j<n;j++){
                int k=mask>>x[j]&1;
                a[k][length[k]++]=j;
            }
            for(int dir=0;dir<4;dir++){
                int pos=0;
                for(int k=0;k<2;k++)for(int j=0;j<length[k];j++)
                    idx[pos++]=a[k][dir>>k&1?length[k]-1-j:j];
                bool ok=true;
                for(int j=u;j<v && ok;j++){
                    int h=q[off+j],z=x[idx[j]];
                    if(!(domain[h]>>z&1)){ok=false;break;}
                    for(int t=u;t<j;t++)if(q[off+t]==h && x[idx[t]]!=z){ok=false;break;}
                }
                if(!ok)continue;
                any=true;
                for(int j=u;j<v;j++)support[q[j+off]]|=1u<<x[idx[j]];
            }
            if(!mask)break;
        }
#else
        for(int mask=0;mask<(1<<d);mask++){
            int y[40],l=0,r=n;
            for(int z:x)if(mask>>id[z]&1)y[l++]=z;else y[--r]=z;
            for(int dir=0;dir<4;dir++){
                if(dir%2)reverse(y,y+l);else reverse(y+l,y+n);
                bool ok=true;
                for(int j=u;j<v;j++){
                    if(!(domain[q[j+off]]>>y[j]&1) || (prev[j]>=0 && y[j]!=y[prev[j]])){
                        ok=false;break;
                    }
                }
                if(!ok)continue;
                any=true;
                for(int j=u;j<v;j++)support[q[j+off]]|=1u<<y[j];
            }
        }
#endif
        if(!any)return false;
        for(int j=u;j<v;j++){
            int h=q[j+off];Set before=domain[h];
            domain[h]&=support[h];change|=before!=domain[h];
            assert(domain[h]);
        }
        return true;
    }
};
int reject(const vector<Verse>& lines,const Row& q,int s){
    Set dom[83];fill_n(dom,83,~0u);bool change;
    Row touched;
    for(int i=0;i<int(lines.size());i++){
        auto& z=lines[i];
        if(z.start>=s+int(q.size()))break;
        if(z.start+z.n>s)touched.push_back(i);
    }
#ifdef CHECK
    reverse(touched.begin(),touched.end());
#endif
    do{
        change=false;
        for(int i:touched)if(!lines[i].update(q,s,dom,change))return i+1;
    }while(change);
    return 0;
}
int main(int argc,char** argv){
    assert(argc==2);ifstream inputs(argv[1]);
    ios::sync_with_stdio(false);cin.tie(nullptr);
    vowel=readrow();vector<Row> qs;
    for(int p=0;p<9;p++)qs.push_back(readrow());
    int cases;cin>>cases;
    while(cases--){readrow();readrow();int s;cin>>s;}
    for(int r=0;r<100;r++){
        vector<Verse> lines;int count;cin>>count;Row plant;
        while(count--){
            Row x=readrow();lines.emplace_back(x,plant.size());
            Row rails[2];for(int v:x)rails[(v+count)%3==0].push_back(v);
            for(int a=0;a<2;a++)if(count>>a&1)reverse(rails[a].begin(),rails[a].end());
            for(auto& row:rails)plant.insert(plant.end(),row.begin(),row.end());
        }
        while(true){
            int id,p,s;inputs>>id>>p>>s;assert(inputs && id==r);
            if(p<0)break;
            assert(!reject(lines,Row(plant.begin()+s,plant.begin()+s+qs[p].size()),s));
            cout<<r<<" "<<p<<" "<<s<<" "<<reject(lines,qs[p],s)<<"\n";
        }
        cout.flush();
    }
}
