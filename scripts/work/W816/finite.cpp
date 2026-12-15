// Exhaust every set of edge masks mod 6. The reference tabulates all
// assignments, then closes the table upward, one inclusion bit at a time.
#ifdef SQUARE
#include "difference.hpp"
#else
#include "signed.hpp"
#endif
using namespace std;
using Byte=unsigned char;
constexpr int M6=6;
using Vec=vector<Byte>;
void upward(Vec& a){
    for(size_t step=1;step<a.size();step*=2)
        for(size_t x=0;x<a.size();x+=2*step)
            for(size_t j=0;j<step;j++)a[x+j+step]|=a[x+j];
}
#ifdef SQUARE
int main(){
    double start=now();
    Vec reference(1u<<24),seen(reference.size());
    const int left[]={0,0,1,1},right[]={2,3,2,3};
    vector<vector<int>> shifts;
    for(int a=0;a<6;a++)for(int b=0;b<6;b++)
        for(int c=0;c<6;c++)for(int d=0;d<6;d++){
            int h[]={a,b,c,d};
            int key=0;vector<int> shift;
            for(int i=0;i<4;i++){
                int diff=(6+h[left[i]]-h[right[i]])%6;
                key|=1<<(6*i+diff);shift.push_back(diff);
            }
            reference[key]=1;
            if(!a)shifts.push_back(shift);
        }
    upward(reference);
    int sat=0,local=0,closed=0,traversals=0,proofs=0;
    for(int key=0;key<(1<<24);key++){
        U mask[4];bool empty=false;
        for(int i=0;i<4;i++){mask[i]=(key>>(6*i))&63;empty|=!mask[i];}
        if(empty){assert(!reference[key]);local++;continue;}
        if(reference[key])sat++;else closed++;
        if(seen[key])continue;
        vector<Edge> edges;
        for(int i=0;i<4;i++)edges.push_back({left[i],right[i],mask[i]});
        Search s{};s.m=6;s.n=4;s.budget.end=start+60;
        s.setup(edges);
        Domains domains;domains.fill(63);
        bool yes=s.visit(domains);traversals++;
        if(!yes){
            Checker check(s.proof);check.n=4;check.m=6;check.budget.end=start+60;
            check.init(edges,s.roots);
            for(int i:s.roots)domains[i]=1;
            check.read(domains);
            assert(check.cursor==s.proof.size());proofs++;
        }
        // Adding a constant to all vertex translations changes no difference.
        for(auto& step:shifts){
            int other=0;
            for(int i=0;i<4;i++){
                U v=((mask[i]<<step[i])|(mask[i]>>(6-step[i])))&63;
                other|=v<<(6*i);
            }
            assert(yes==reference[other]);seen[other]=1;
        }
        assert(seen[key]);
    }
    assert(sat+local+closed==(1<<24));
    printf("square %d %d %d %d %d %.7f\n",sat,local,closed,traversals,proofs,now()-start);
}
#else
int main(){
    for(int example=0;example<2;example++){
        double start=cpu();
        int sat=0,local=0,closed=0,branched=0;
        int n=example?2:3;
        for(int sign:{1,-1})for(int constant=0;constant<6;constant++){
            vector<Input> edges=example?vector<Input>{{0,0,0},{0,1,0},{1,0,0}}:
                                        vector<Input>{{0,1,0},{1,2,0},{2,0,0}};
            Vec reference(1u<<18);
            for(int a=0;a<6;a++)for(int b=0;b<6;b++)for(int c=0;c<(example?1:6);c++){
                int h[]={a,b,c};int key=0;
                for(int i=0;i<3;i++){
                    int x=(6+h[edges[i].g]+sign*h[edges[i].h]+constant)%6;
                    key|=1<<(6*i+x);
                }
                reference[key]=1;
            }
            upward(reference);
            for(int key=0;key<(1<<18);key++){
                bool empty=false;
                for(int i=0;i<3;i++){
                    edges[i].set=(key>>(6*i))&63;
                    empty|=!edges[i].set;
                }
                Search s{};s.n=n;s.m=6;s.e=sign;s.d=constant;s.budget.end=start+60;
                s.setup(edges);
                bool result=s.solve(s.initial);
                assert(result==reference[key]);
                if(result){
                    sat++;assert(!empty);
                    for(auto x:edges){
                        int z=(6+low(s.answer[x.g])+sign*low(s.answer[x.h])+constant)%6;
                        assert(x.set&(1u<<z));
                    }
                }else{
                    if(empty)local++;else closed++;
                    Checker v(s.proof);v.m=6;v.n=n;v.budget.end=start+60;
                    v.setup(edges,sign,constant,s.anchor);
                    v.read(v.start);
                    assert(v.cursor==s.proof.size());
                    branched+=v.cursor>1;
                }
            }
        }
        assert(sat+local+closed==12*(1<<18));
        printf("%s %d %d %d %d %d %.7f\n",example?"reverse":"triangle",sat,local,closed,
               sat+local+closed,branched,cpu()-start);
    }
}
#endif
