#define W610_DISTANCE_LIBRARY
#include "distance.cpp"

// Extra sentinels allow counting a missing singleton as a deficit.
Groups all_groups(const V& y){
    map<int,V> index;
    for(int j=0;j<int(y.size());++j)index[y[j]].push_back(j);
    Groups result;
    for(auto &p:index)result.push_back(p.second);
    return result;
}
int cost(const Mask* s,const Groups& g){
    int total=0;
    for(auto &a:g){
        Mask m[7]={};
        for(int i:a){
            Mask carry=s[i];
            for(int j=0;carry;++j){
                Mask old=m[j];
                m[j]|=carry;
                carry&=old;
            }
        }
        total+=a.size();
        for(int j=0;m[j];++j)--total;
    }
    return total;
}
Sets bands(const Sets& x,int g,int n){
    Sets b(x.size()+2*g+n);
    for(int i=0;i<int(x.size());++i)for(int j=0;j<=g;++j)b[i+j]|=x[i];
    return b;
}
void check_tiny(){
    // Enumerate all binary rank strings, source strings and monotone paths,
    // including starts and stops anywhere in a length-four source.
    long paths=0;
    for(int wire=0;wire<16;++wire)for(int text=0;text<16;++text){
        V y;Sets x;
        for(int j=0;j<4;++j){y.push_back(wire>>j&1);x.push_back(1u<<(text>>j&1));}
        auto g=all_groups(y);
        int lb=4;
        for(int d=0;d<=4;++d){
            Sets b=bands(x,d,4);
            for(int a=0;a<=2*d;++a)lb=min(lb,max(d,cost(&b[a],g)));
        }
        Sets z(4);
        auto go=[&](auto &self,int i,int j,int gaps)->void{
            if(j==4){
                ++paths;
                assert(lb<=gaps+frequency(z.data(),g));
                return;
            }
            if(i<4){
                z[j]=x[i];self(self,i+1,j+1,gaps);
                self(self,i+1,j,gaps+1);
            }
            z[j]=0;self(self,i,j+1,gaps);
        };
        for(int i=0;i<=4;++i)go(go,i,0,0);
    }
    cerr<<"tiny alignments "<<paths<<"\n";
}
int main(){
    auto start=chrono::steady_clock::now();
    check_tiny();
    ifstream packets(root+"packets"),books(root+"books");
    vector<Query> queries;
    for(int p=0;p<9;++p){string s; packets>>s;queries.emplace_back(p,s);}
    ofstream out("results/work/W610/drift.tsv");
    out<<"lang\tpanel\tgaps\twindows\tdeficit\tties\truno\tbase\trunning_bound\n";
    for(int h=0;h<2;++h){
        vector<Sets> src;
        for(int r=1;r<=50;++r){
            Book b=readrun(books);Sets s;
            for(auto& l:b)for(auto& w:l)for(int j=0;j<int(w.size());++j)
                s.push_back((1u<<(w[j]-65))|(1u<<(w[w.size()-1-j]-65)));
            src.push_back(s);
        }
        for(int p=0;p<9;++p){
            int n=queries[p].y.size(),bound=n;
            auto groups=all_groups(queries[p].y);
            for(int g=0;g<bound;++g){
                Record row;
                for(int r=0;r<50;++r){
                    auto &s=src[r];
                    auto b=bands(s,g,n);
                    for(int i=0;i<int(s.size())+2*g;++i){
                        Mask check=0;
                        for(int j=max(i-g,0);j<=i&&j<int(s.size());++j)check|=s[j];
                        assert(check==b[i]);
                    }
                    for(int a=-g;a<=int(s.size())-n+g;++a){
                        int z=cost(&b[a+g],groups);
                        assert(z==frequency(&b[a+g],groups));
                        row.add(z,r+1,a);
                    }
                }
                bound=min(bound,max(g,row.best));
                out<<h<<'\t'<<p<<'\t'<<g<<'\t'<<row.n<<'\t'<<row.best<<'\t'<<row.hits<<'\t'<<row.r<<'\t'<<row.a<<'\t'<<bound<<'\n';
            }
            cerr<<h<<" "<<p<<" "<<bound<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"s\n";
        }
    }
}
