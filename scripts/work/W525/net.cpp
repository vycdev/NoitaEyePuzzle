// Anonymous two-hop directed graph network. All training is synthetic.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
using namespace std;
constexpr int H=12,V=83,C=3,B=48,TR=4096*3,CA=1024*3;
using Vec=array<double,H>;
using Log=array<double,C>;
using Map=array<Vec,V>;
using Hyp=array<Log,V>;
constexpr int E=H*H,A=E+2*3*E,OUT=A+H*C,NP=OUT+H*C;
using Weights=array<double,NP>;
string path="generated/work_W525/";
struct Edge {unsigned char u,v;};
struct Graph{
    array<array<unsigned char,11>,V> a={};
    array<unsigned char,V> target={};
    vector<Edge> edges;
    array<double,V> invIn={},invOut={};
    int label;
};
vector<pair<int,int>> runs;
char vowels[28];
Graph load(istream& f,int lab){
    Graph g;g.label=lab;
    unsigned char key[V],body[1027];
    f.read((char*)key,V);f.read((char*)body,1027);assert(f);
    int panels[V]={},hist[V][V]={},which[V][V]={},ret[V][V]={};
    for(auto [l,h]:runs){
        for(int j=l;j<h;j++){
            int u=body[j];
            g.a[u][0]++;
            if(j+1<h){
                int v=body[j+1];
                g.edges.push_back({body[j],body[j+1]});
                hist[u][v]++;
                if(j+2<h && u==body[j+2])ret[u][v]=1;
            }
        }
    }
    int panel=0,base=0;
    for(int n:{98,102,117,101,136,123,118,119,113}){
        for(auto [l,h]:runs)if(l>=base&&h<=base+n)for(int j=l;j<h;j++){
            panels[body[j]]|=1<<panel;
            if(j+1<h)which[body[j]][body[j+1]]|=1<<panel;
        }
        panel++;base+=n;
    }
    for(int i=0;i<V;i++){
        g.target[i]=key[i]==28?2:vowels[key[i]];
        auto& z=g.a[i];z[1]=__builtin_popcount(panels[i]);
        int in=0,out=0;
        for(int j=0;j<V;j++){
            int x=hist[i][j],y=hist[j][i];
            in+=y;out+=x;
            z[2]+=x>0;z[3]+=y>0;
            z[4]+=x>1;z[5]+=y>1;
            z[6]+=(x&&y);z[7]+=ret[i][j];
            z[8]+=__builtin_popcount(which[i][j])>1;
            z[9]+=__builtin_popcount(which[j][i])>1;
        }
        g.invIn[i]=in?1./in:0;
        g.invOut[i]=out?1./out:0;
        z[10]=g.target[i]==2;
    }
    return g;
}
template<size_t N> inline void plusScaled(array<double,N>& y,double v,const array<double,N>& x){
    for(int i=0;i<int(N);i++)y[i]+=v*x[i];
}
template<int D> inline Vec project(const array<double,D>& x,const double* w){
    Vec y={};
    for(int j=0;j<D;j++)for(int k=0;k<H;k++)y[k]+=x[j]*w[j*H+k];
    for(double& z:y)z=tanh(z);
    return y;
}
template<int D> inline array<double,D> backward(const array<double,D>& x,const Vec& y,Vec dy,
                                               const double* w,double* dw){
    array<double,D> dx={};
    for(int k=0;k<H;k++)dy[k]*=1-y[k]*y[k];
    for(int j=0;j<D;j++)for(int k=0;k<H;k++){
        dw[j*H+k]+=dy[k]*x[j];
        dx[j]+=dy[k]*w[j*H+k];
    }
    return dx;
}
Log soft(Log z){
    double high=*max_element(z.begin(),z.end()),s=0;
    for(double& x:z)s+=x=exp(x-high);
    for(double& x:z)x/=s;
    return z;
}
Log read(const Vec& x,const double* w){
    Log z={};
    for(int i=0;i<H;i++)for(int c=0;c<C;c++)z[c]+=x[i]*w[C*i+c];
    return z;
}
void pull(const Vec& x,Vec& dx,Log z,int lab,double scale,const double* w,double* dw){
    z[lab]-=1;
    for(int i=0;i<H;i++)for(int c=0;c<C;c++){
        dw[C*i+c]+=scale*z[c]*x[i];
        dx[i]+=scale*z[c]*w[C*i+c];
    }
}
using Wide=array<double,3*H>;
struct Prediction{Log score;array<double,V> prob;double loss;};
Prediction forward(const Graph& g,int mode,const Weights& w,Weights* grad){
    Map raw={},x[3];
    array<Wide,V> f[2]={};
    for(int i=0;i<V;i++){
        for(int j=0;j<(mode==0?2:mode==1?10:11);j++)
            raw[i][j]=g.a[i][j]/(j<4?6.:j==10?1.:2.);
        raw[i][11]=1;
        x[0][i]=project<H>(raw[i],w.data());
    }
    for(int t=0;t<2;t++){
        auto& z=f[t];
        for(int i=0;i<V;i++)copy(x[t][i].begin(),x[t][i].end(),z[i].begin());
        if(mode)for(auto [u,v]:g.edges)for(int k=0;k<H;k++){
            z[v][H+k]+=x[t][u][k]*g.invIn[v];
            z[u][2*H+k]+=x[t][v][k]*g.invOut[u];
        }
        for(int i=0;i<V;i++)x[t+1][i]=project<3*H>(z[i],w.data()+E+3*E*t);
    }
    Vec mean={},dm={};
    for(auto& row:x[2])plusScaled(mean,.1,row);
    Prediction pred;
    pred.score=read(mean,w.data()+OUT);
    Log probs=soft(pred.score);
    pred.loss=-log(probs[g.label]);
    if(grad)pull(mean,dm,probs,g.label,1,w.data()+OUT,grad->data()+OUT);
    Map dx={};
    for(int i=0;i<V;i++){
        auto q=soft(read(x[2][i],w.data()+A));
        pred.prob[i]=q[2];
        pred.loss-=log(q[g.target[i]])/V;
        if(grad){
            plusScaled(dx[i],.1,dm);
            pull(x[2][i],dx[i],q,g.target[i],1./V,w.data()+A,grad->data()+A);
        }
    }
    if(!grad)return pred;
    for(int t=1;t>=0;t--){
        int offset=E+3*E*t;
        for(int i=0;i<V;i++){
            f[t][i]=backward<3*H>(f[t][i],x[t+1][i],dx[i],w.data()+offset,grad->data()+offset);
            copy_n(f[t][i].begin(),H,dx[i].begin());
        }
        if(mode)for(auto [u,v]:g.edges)for(int k=0;k<H;k++){
            dx[u][k]+=f[t][v][H+k]*g.invIn[v];
            dx[v][k]+=f[t][u][2*H+k]*g.invOut[u];
        }
    }
    for(int i=0;i<V;i++)backward<H>(raw[i],x[0][i],dx[i],w.data(),grad->data());
    return pred;
}
// Second inference path: permute node IDs and gather predecessor/successor lists.
void replay(const Graph& g,int mode,const Weights& w,const Prediction& pred){
    Map cur={},next={};
    vector<int> in[V],out[V];
    auto id=[](int j){return (17*j+11)%83;};
    if(mode)for(auto [u,v]:g.edges){
        in[id(v)].push_back(id(u));out[id(u)].push_back(id(v));
    }
    for(int i=0;i<V;i++)for(int k=0;k<H;k++){
        double y=w[11*H+k];
        for(int j=0;j<(mode==0?2:mode==1?10:11);j++)
            y+=w[j*H+k]*g.a[i][j]/(j<4?6.:j==10?1.:2.);
        cur[id(i)][k]=tanh(y);
    }
    for(int t=0;t<2;t++){
        for(int j=0;j<V;j++){
            Vec u={},v={};
            for(int x:in[j])plusScaled(u,1.,cur[x]);
            for(int x:out[j])plusScaled(v,1.,cur[x]);
            for(int k=0;k<H;k++){
                double z=0;
                for(int l=0;l<H;l++){
                    int m=E+3*E*t+l*H+k;
                    z+=w[m]*cur[j][l]+w[m+E]*u[l]/max(1,int(in[j].size()))+
                       w[m+2*E]*v[l]/max(1,int(out[j].size()));
                }
                next[j][k]=tanh(z);
            }
        }
        cur=next;
    }
    Log q={};
    for(int i=0;i<V;i++){
        auto& row=cur[id(i)];
        for(int k=0;k<H;k++)for(int c=0;c<C;c++)q[c]+=row[k]*w[OUT+k*C+c]*.1;
        auto y=soft(read(row,w.data()+A));
        assert(abs(y[2]-pred.prob[i])<1e-10);
    }
    for(int c=0;c<C;c++)assert(abs(q[c]-pred.score[c])<1e-9);
}
int main(int argc,char** argv){
    string lang=argv[1];
    bool direct=argc==3 && string(argv[2])=="direct";
    int TE=2048*(direct?12:9), reps=direct?2:3;
    string tag=lang+(direct?"Direct":"");
    ifstream in(path+tag+".bin",ios::binary),ev(path+lang+"Net.bin",ios::binary),mask(path+"mask.txt");
    in.read(vowels,28);
    int base=0;
    for(int p=0;p<9;p++){
        int n;string bits;mask>>n>>bits;
        for(int j=0;j<n;j++)if(bits[j]=='1'){
            if(!j||bits[j-1]=='0')runs.push_back({base+j,base+j});
            runs.back().second++;
        }
        base+=n;
    }
    assert(base==1027);
    vector<Graph> data;
    for(int i=0;i<TR+CA;i++)data.push_back(load(in,i%3));
    for(int i=0;i<TE;i++)data.push_back(load(direct?in:ev,0));
    assert((direct?in:ev).peek()==EOF);
    ofstream params(path+tag+"Param.txt"),results(path+tag+"Logit.txt");
    params<<setprecision(17);results<<setprecision(17);
    auto start=chrono::steady_clock::now();
    auto elapsed=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count();};
    for(int mode=direct?1:0;mode<3;mode++){
        vector<Log> scores(CA+TE);
        vector<array<double,V>> post(CA+TE);
        for(int rep=0;rep<reps;rep++){
            mt19937_64 rnd(525000+(lang=="FI"?100:0)+10*mode+rep);
            Weights w,m={},v={};
            for(auto& x:w)x=double(rnd()>>11)/9007199254740992.*.6-.3;
            if(rep==0){
                Weights dw={};
                forward(data[0],mode,w,&dw);
                for(int j=0;j<NP;j+=13){
                    auto a=w,b=w;
                    a[j]+=1.e-5;b[j]-=1.e-5;
                    double diff=(forward(data[0],mode,a,nullptr).loss-forward(data[0],mode,b,nullptr).loss)/2.e-5;
                    assert(abs(diff-dw[j])<1.e-6);
                }
            }
            vector<int> order(TR);iota(order.begin(),order.end(),0);
            double b1=1,b2=1;
            for(int epoch=0;epoch<12;epoch++){
                shuffle(order.begin(),order.end(),rnd);
                for(int j=0;j<TR;j+=B){
                    Weights dw={};
                    for(int i=j;i<j+B;i++)forward(data[order[i]],mode,w,&dw);
                    b1*=.9;b2*=.999;
                    for(int k=0;k<NP;k++){
                        double x=dw[k]/B;
                        m[k]=.9*m[k]+.1*x;v[k]=.999*v[k]+.001*x*x;
                        w[k]-=.003*(m[k]/(1-b1))/(sqrt(v[k]/(1-b2))+1.e-8);
                    }
                    if(elapsed()>1500){cerr<<"UNKNOWN cap"<<endl;return 2;}
                }
            }
            for(double x:w)params<<x<<" ";
            params<<endl;
            for(int i=0;i<CA+TE;i++){
                auto pred=forward(data[TR+i],mode,w,nullptr);
                replay(data[TR+i],mode,w,pred);
                plusScaled(scores[i],1./reps,pred.score);
                plusScaled(post[i],1./reps,pred.prob);
            }
            cout<<mode<<" "<<rep<<" "<<elapsed()<<endl;
        }
        for(int i=0;i<CA+TE;i++){
            for(double v:scores[i])results<<v<<" ";
            for(double v:post[i])results<<v<<" ";
            results<<"\n";
        }
    }
    assert(elapsed()<=1500);
}
