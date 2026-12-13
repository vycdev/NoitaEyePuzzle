// Test only domain support. No cipher alphabet or recovery objective.
#define W618_LIBRARY
#include <fstream>
#include <cstring>
#ifdef CHECK
#include "splitcheck.cpp"
using Set=unsigned;
using Line=Verse;
#else
#include "split.cpp"
#endif
struct Span{
    const Line* line;
    int h[64],times[84]={};
    int n;
    void init(const Line& z,int off,const Row& q,const int* freq){
        line=&z;n=z.n;
        for(int i=0;i<n;++i){
            int t=i+off;
            h[i]=(t<0||t>=int(q.size())||freq[q[t]]==1)?83:q[t];
            times[h[i]]++;
        }
    }
    bool paths(Set* allow,Set* out){
#ifdef CHECK
        Grid z;
        copy_n(allow,n,z.allow);
        if(!z.paths(*line))return false;
        copy_n(z.letters,n,out);return true;
#else
        return line->support(allow,out);
#endif
    }
    // Project complete rail paths that agree internally at all duplicate ranks.
    bool local(Set* d,Set* accum){
        Set out[64],e[64];
        if(!paths(d,out))return false;
        int split=-1,best=33;
        Set options=0;
        for(int j=0;j<n;j++){
            if(h[j]==83){e[j]=~0u;continue;}
            e[j]=out[j];
            if(times[h[j]]==1)continue;
            for(int t=0;t<n;t++)if(h[t]==h[j])e[j]&=out[t];
            if(!e[j])return false;
            if(d[j]==e[j] && !(d[j]&(d[j]-1)))continue;
            int k=__builtin_popcount(e[j]);
#ifdef CHECK
            if(k<=best)
#else
            if(k<best)
#endif
            {best=k;split=h[j];options=e[j];}
        }
        if(split<0){
            for(int i=0;i<n;i++)accum[i]|=e[i];
            return true;
        }
        bool ok=false;
        for(Set z=options;z;z&=z-1){
            for(int t=0;t<n;t++)if(h[t]==split)e[t]=z&-z;
            ok|=local(e,accum);
        }
        return ok;
    }
    bool narrow(Set* domain,bool strong,bool& changed){
        Set d[64],out[64]={};
        for(int i=0;i<n;i++)d[i]=domain[h[i]];
        if(!(strong?local(d,out):paths(d,out)))return false;
        for(int i=0;i<n;i++)if(h[i]!=83){
            auto& z=domain[h[i]];Set before=z;
            z&=out[i];if(!z)return false;
            changed|=before!=z;
        }
        return true;
    }
};
struct Packet{
    Span lines[12];int n;
    Set init[84];Row needed;
    Packet(const Book& b,int s,const Row& q){
        int freq[83]={};for(int v:q)freq[v]++;
        for(int i=0;i<83;i++)if(freq[i]>1)needed.push_back(i);
        fill_n(init,84,~0u);
        int start=b.ids[s];n=b.ids[s+q.size()-1]-start+1;assert(n<=12);
#ifdef CHECK
        int off=b.lines[start].start-s;
#else
        int off=-b.cols[s];
#endif
        for(int i=0;i<n;i++){
            const auto& line=b.lines[start+i];
            lines[i].init(line,off,q,freq);off+=line.n;
            for(int t=0;t<line.n;t++)if(lines[i].h[t]!=83)init[lines[i].h[t]]&=line.inventory;
        }
    }
    bool propagate(Set* domain,bool strong){
        bool change;
        do{
            change=false;
            for(int i=0;i<n;i++){
#ifdef CHECK
                int j=n-1-i;
#else
                int j=i;
#endif
                if(!lines[j].narrow(domain,strong,change))return false;
            }
        }while(change);
        return true;
    }
    int classify(){
        assert(propagate(init,false));
        if(!propagate(init,true))return 0;
        bool changed;
        do{
            changed=false;
            for(int h:needed){
                if(!(init[h]&(init[h]-1)))continue;
                for(Set z=init[h];z;z&=z-1){
                    Set trial[84];copy_n(init,84,trial);trial[h]=z&-z;
                    if(!propagate(trial,true)){
                        init[h]&=~trial_bit(z);
                        if(!init[h] || !propagate(init,true))return 1;
                        changed=true;
                    }
                }
            }
        }while(changed);
        return 2;
    }
    static Set trial_bit(Set z){return z&-z;}
};
int main(int argc,char** argv){
    assert(argc==2);ifstream inputs(argv[1]);
    ios::sync_with_stdio(false);cin.tie(nullptr);
    vowel=readrow();vector<Row> qs;
    for(int p=0;p<9;p++)qs.push_back(readrow());
    int cases;cin>>cases;
    while(cases--){readrow();readrow();int s;cin>>s;}
    for(int r=0;r<100;r++){
        Book b;int count;cin>>count;Row plant;
        while(count--){
            Row x=readrow();b.add(x);
            Row rails[2];
            for(int j=0;j<int(x.size());j++)rails[vowel[x[(j+7)%x.size()]]].push_back(x[j]);
            if(count%2)swap(rails[0],rails[1]);
            if(count%3)reverse(rails[1].begin(),rails[1].end());
            for(auto& row:rails)plant.insert(plant.end(),row.begin(),row.end());
        }
        // A natural reallocation, with many ranks repeated and a clipped right edge.
        plant.resize(135);
        assert(Packet(b,0,plant).classify()==2);
        int id,p,s;
        while(true){
            if(!(inputs>>id>>p>>s))return 0;
            assert(id==r);if(p<0)break;
            int k=Packet(b,s,qs[p]).classify();
            cout<<r<<" "<<p<<" "<<s<<" "<<k<<"\n";
        }
        cout<<r<<" -1 -1 -1\n";cout.flush();
    }
}
