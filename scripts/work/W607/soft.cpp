#define BRANCH_INCLUDE
#include "branch.cpp"

#include <deque>
using V=vector<double>;
using A=array<double,4>;
double dot(const V& a,const V& b){return inner_product(a.begin(),a.end(),b.begin(),0.0);}
V sub(V a,const V& b){for(int i=0;i<int(a.size());i++)a[i]-=b[i];return a;}
void add(V& a,double t,const V& b){for(int i=0;i<int(a.size());i++)a[i]+=t*b[i];}
constexpr double tiny=-1e30;
double mix(double x,double y){
    if(x<y)swap(x,y);
    return x-y>44?x:x+log1p(exp(y-x));
}
struct Soft:Search{
    using Search::Search;
    double eval(const V& price,double temp,V& grad,V& keep){
        fill(grad.begin(),grad.end(),1);
        fill(keep.begin(),keep.end(),0);
        V p=price;
        for(auto &x:p)x/=temp;
        double score=accumulate(p.begin(),p.end(),0.0);
        for(int i=0;i<n;i++){
            // Slack is the option of emitting a special sign.
            double z=(x[i]==20&&choice[i]!=0?1.0/temp:0)-p[i];
            if(choice[i]==1){
                if(x[i]==20){score+=z;grad[i]--;keep[i]=1;}
            }else{
                double a=mix(0,z);
                score+=a;grad[i]-=exp(z-a);
                if(x[i]==20&&choice[i]!=0)keep[i]=exp(z-a);
            }
        }
        for(int j=0;j<20;j++){
            A f[nmax+1];f[0]={0,tiny,tiny,tiny};
            for(int i=0;i<n;i++){
                f[i+1]=f[i];
                if(choice[i]==1){
                    if(x[i]==j){
                        f[i+1].fill(tiny);
                        f[i+1][(v[i]+1)%4]=f[i][v[i]]+1.0/temp-p[i];
                    }
                }else for(int r=0;r<4;r++){
                    int s=(r+1)%4;
                    double z=f[i][r]+(x[i]==j&&v[i]==r&&choice[i]!=0?1.0/temp:0)-p[i];
                    f[i+1][s]=mix(f[i+1][s],z);
                }
            }
            double part=tiny;
            for(double x:f[n])part=mix(part,x);
            if(part<tiny/2)return tiny;
            score+=part;
            A back{};
            for(int i=n-1;i>=0;i--){
                if(choice[i]==1){
                    if(x[i]==j){
                        double z=back[(v[i]+1)%4]+1.0/temp-p[i];
                        back.fill(tiny);back[v[i]]=z;
                        grad[i]--;keep[i]=1;
                    }
                    continue;
                }
                A old=back;
                for(int r=0;r<4;r++){
                    bool hit=x[i]==j&&v[i]==r&&choice[i]!=0;
                    double z=old[(r+1)%4]+(hit?1.0/temp:0)-p[i];
                    double w=f[i][r]+z-part;
                    double prob=w<-50?0:exp(w);
                    grad[i]-=prob;
                    if(hit)keep[i]=prob;
                    back[r]=mix(old[r],z);
                }
            }
            assert(abs(part-back[0])<1e-6);
        }
        return score*temp;
    }
    bool over(){return double(clock()-start)/CLOCKS_PER_SEC>=150||nodes>2000||leaves>1000;}
    string prove(V p){
        nodes++;
        if(over()){cap=true;return "";}
        I q(n),use(n),hit(n);
        V grad(n),keep(n);
        struct Step{V s,y;double rho;};
        auto test=[&]()->string{
            for(int i=0;i<n;i++)q[i]=clamp(int(round(scale*p[i])),0,scale);
            int score=upper(q,use,hit);
            if(score<target*scale){
                leaves++;
                ostringstream out;out<<"L";
                for(int x:q)out<<" "<<x;
                return out.str()+"\n";
            }
            if(accumulate(hit.begin(),hit.end(),0)>=target&&feasible(hit)){
                solution=hit;return "win";
            }
            return "";
        };
        auto z=test();if(!z.empty())return z;
        for(double temp:{.02,.004,.0008,.00016}){
            double val=eval(p,temp,grad,keep);
            deque<Step> history;
            for(int k=0;k<65;k++){
                if(over()){cap=true;return "";}
                if(dot(grad,grad)<1e-9)break;
                V d=grad;
                double alpha[12];
                for(int t=int(history.size())-1;t>=0;t--){
                    auto &h=history[t];
                    alpha[t]=dot(h.s,d)*h.rho;
                    add(d,-alpha[t],h.y);
                }
                double h0=temp;
                if(!history.empty()){
                    auto &h=history.back();h0=1/(dot(h.y,h.y)*h.rho);
                }
                for(auto &v:d)v*=h0;
                for(int t=0;t<int(history.size());t++){
                    auto &h=history[t];
                    add(d,alpha[t]-dot(d,h.y)*h.rho,h.s);
                }
                double rate=1,desc=dot(d,grad),trial=0;
                V next,ng(n),nk(n);
                do{
                    next=p;add(next,-rate,d);for(auto &a:next)a=clamp(a,0.0,1.0);
                    trial=eval(next,temp,ng,nk);
                    if(trial<val-.0001*rate*desc)break;
                    rate*=.5;
                }while(rate>1e-9);
                if(rate<=1e-9)break;
                V s=sub(next,p),y=sub(ng,grad);
                double curv=dot(s,y);
                if(curv>1e-12){
                    if(history.size()==12)history.pop_front();
                    history.push_back({s,y,1/curv});
                }
                p=next;grad=ng;keep=nk;val=trial;
                auto cert=test();if(!cert.empty())return cert;
            }
        }
        int j=-1;double best=-1;
        for(int i=0;i<n;i++)if(choice[i]<0){
            double z=min(keep[i],1-keep[i]);
            if(z>best){best=z;j=i;}
        }
        if(j<0){
            if(accumulate(choice.begin(),choice.end(),0)>=target&&feasible(choice)){solution=choice;return "";}
            leaves++;return "F\n";
        }
        choice[j]=1;
        string l=prove(p);
        if(cap||!solution.empty())return "";
        choice[j]=0;
        string r=prove(p);
        choice[j]=-1;
        return "S "+to_string(j)+"\n"+l+r;
    }
};
int main(){
    int n,a,t;
    while(cin>>n>>a>>t){
        I y(n);V p(n);
        for(int &x:y)cin>>x;
        for(double &x:p){cin>>x;x/=scale;}
        Soft z(y,a,t);
        string cert=z.prove(p);
        if(z.cap||z.over())cout<<"CAP\n";
        else if(!z.solution.empty()){
            cout<<"W ";
            for(int x:z.solution)cout<<x;
            cout<<"\n";
        }else cout<<cert;
        cout<<"END "<<z.nodes<<" "<<z.leaves<<" "<<double(clock()-z.start)/CLOCKS_PER_SEC<<endl;
    }
}
