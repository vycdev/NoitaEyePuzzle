#define W610_LIBRARY
#include "scan.cpp"
// Deterministic plants. One fresh rank for a repeat of an identical
// doubly-flagged signature makes both exact spellings fail there.
int main(){
    auto start=chrono::steady_clock::now();
    ifstream packets(root+"packets"),books(root+"books");
    int head;ifstream headfile(root+"head");headfile>>head;assert(headfile);
    V lengths;
    for(int p=0;p<9;++p){string s; packets>>s;lengths.push_back(s.size());}
    ofstream out("results/work/W610/stress.tsv");
    out<<"lang\td\ttriples\tcomparisons\n";
    for(int h=0;h<2;++h){
        vector<Book> runs;
        for(int i=0;i<50;++i)runs.push_back(readrun(books));
        for(int d=0;d<7;++d){
            long long checked=0;int cases=0;
            for(int p=0;p<9;++p){
                int n=lengths[p];
                Text t(runs[(7*p+d)%50],d);
                int last=t.v[2].size()-n;
                vector<Query> queries;
                V coords;
                for(int a:{0,1,62,63,64,65,126,127,128,129,last}){
                    string y;
                    for(int i=0;i<n;++i){
                        int c=t.v[0][a+i];
                        y+=char(33+c+(c>=head));
                    }
                    string z=y;
                    for(int j=n-1;j>0&&z==y;--j)for(int i=0;i<j;++i)
                        if(y[i]==y[j]&&t.v[1][a+i]==t.v[1][a+j]){
                            z[j]=char(33+(head==82?81:82));break;
                        }
                    assert(z!=y);
                    string bad=z;
                    for(int j=n-1;j>1&&bad==z;--j)for(int i=0;i<j-1;++i){
                        if(t.v[2][a+i]!=t.v[2][a+j]&&z[i]!=z[j-1]&&(j==n-1||z[i]!=z[j+1])){
                            bad[j]=z[i];break;
                        }
                    }
                    assert(bad!=z);
                    for(auto &s:{y,z,bad}){
                        assert(s[0]!=head+33&&adjacent_find(s.begin(),s.end())==s.end());
                        queries.emplace_back(queries.size(),s);
                        coords.push_back(a);
                    }
                    ++cases;
                }
                auto got=scan(t,queries);
                for(int q=0;q<int(queries.size());++q)for(int m=0;m<3;++m){
                    Best best;
                    V hits=replay(t.v[m],queries[q].y,m==2,best,0);
                    assert(got[q][m]==hits);
                    bool found=binary_search(hits.begin(),hits.end(),coords[q]);
                    if(q%3==0&&m!=1)assert(found);
                    if(q%3==1)assert(found==(m==2));
                    if(q%3==2)assert(!found);
                    checked+=last+1;
                }
            }
            out<<h<<'\t'<<d<<'\t'<<cases<<'\t'<<checked<<'\n';
        }
    }
    cerr<<"stress "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"s\n";
}
