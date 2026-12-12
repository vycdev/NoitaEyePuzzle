// Regularized discriminants trained only on first 4096 triples.
#include <vector>
#include <array>
#include <iostream>
#include <cassert>
#include <iomanip>
#include <fstream>
#include <cmath>
#include <algorithm>
#include <numeric>
#include <sstream>
#include <chrono>
using namespace std;
string path="generated/work_W525/";
using V=vector<double>;
using Mat=vector<V>;
const int TRAIN=4096,CAL=1024,TEST=2048;
const int U=(TRAIN+CAL)*3,N=U+4*TEST;
struct Sample{
    V f;
    vector<int> pairs;
    int arm;
};
int maptype(int x,int level,const char* vow){
    if(x>=28||level==2)return x;
    return level==0?0:vow[x];
}
int mapped(int v,int lev,const char* vow){
    return 30*maptype(v/30,lev,vow)+maptype(v%30,lev,vow);
}
V train(const vector<Sample>& a,const vector<int>& cols,int rival){
    int n=cols.size();
    Mat mu(3,V(n));
    for(int i=0;i<3*TRAIN;i++){
        int arm=i%3;
        for(int j=0;j<n;j++)mu[arm][j]+=a[i].f[cols[j]]/TRAIN;
    }
    V delta(n),x(n);
    for(int i=0;i<n;i++)delta[i]=mu[0][i]-mu[rival][i];
    Mat S(n,V(n));
    for(int k=0;k<3*TRAIN;k++)if(k%3==0 || k%3==rival){
        for(int i=0;i<n;i++)x[i]=a[k].f[cols[i]]-mu[k%3][i];
        for(int i=0;i<n;i++)for(int j=0;j<=i;j++)S[i][j]+=x[i]*x[j];
    }
    for(int i=0;i<n;i++){
        S[i][i]*=1.1;
        if(!S[i][i]){S[i][i]=1;delta[i]=0;}
    }
    // Cholesky plus triangular solves. Scale of weights cancels at quantile.
    for(int i=0;i<n;i++){
        for(int j=0;j<=i;j++){
            double v=S[i][j];
            for(int k=0;k<j;k++)v-=S[i][k]*S[j][k];
            if(i==j){assert(v>0);S[i][i]=sqrt(v);}
            else S[i][j]=v/S[j][j];
        }
        for(int k=0;k<i;k++)delta[i]-=S[i][k]*delta[k];
        delta[i]/=S[i][i];
    }
    for(int i=n-1;i>=0;i--){
        for(int j=i+1;j<n;j++)delta[i]-=S[j][i]*delta[j];
        delta[i]/=S[i][i];
    }
    return delta;
}
int main(int argc,char** argv){
    assert(argc==2);
    auto start=chrono::steady_clock::now();
    string lang=argv[1];
    ifstream in(path+lang+".txt"),bin(path+lang+".bin",ios::binary);
    char vowels[28];bin.read(vowels,28);
    vector<Sample> a(N);
    const int base=8,graph=25,mark=135,logs=250;
    int totals[3]={},cnt[3][3][900]={};
    for(int i=0;i<N;i++){
        string line;assert(getline(in,line));
        istringstream row(line);
        auto& z=a[i];
        z.arm=i<U?i%3:(i-U)%4;
        z.f.resize(logs);
        for(double& x:z.f)assert(row>>x);
        int p;
        while(row>>p){
            z.pairs.push_back(p);
            if(i<3*TRAIN){
                totals[z.arm]++;
                for(int l=0;l<3;l++)cnt[l][z.arm][mapped(p,l,vowels)]++;
            }
        }
    }
    int sizes[]={3,4,0};
    for(int i=0;i<28;i++)if(lang=="EN"||i<20)sizes[2]++;
    sizes[2]+=2;
    ofstream aug(path+lang+"LL.txt"),scores(path+lang+"Scores.txt"),weights(path+lang+"Weights.txt");
    aug<<setprecision(17);scores<<setprecision(17);weights<<setprecision(17);
    for(auto& z:a){
        z.f.push_back(z.pairs.size());
        for(int l=0;l<3;l++)for(int j=0;j<3;j++){
            double v=0;
            for(int p:z.pairs)v+=log((cnt[l][j][mapped(p,l,vowels)]+.5)/(totals[j]+.5*sizes[l]*sizes[l]));
            z.f.push_back(v);
        }
        for(int k=logs;k<logs+10;k++)aug<<z.f[k]<<" ";
        aug<<"\n";
    }
    for(int model=0;model<8;model++){
        vector<int> cols;
        for(int j=0;j<logs+10;j++){
            bool use=false;
            if(model==0)use=j>=base && j<graph;
            if(model==1)use=j>=4 && j<8;
            if(model==2)use=j<mark;
            if(model==3)use=j<logs;
            if(model>=4 && model<=6)use=j==logs||(j>logs&&(j-logs-1)/3==model-4);
            if(model==7)use=j<=logs||j>=logs+7;
            if(use)cols.push_back(j);
        }
        for(int rival:{1,2}){
            auto w=train(a,cols,rival);
            V q;
            for(int i=TRAIN*3;i<N;i++){
                double v=0;
                for(size_t j=0;j<w.size();j++)v+=w[j]*a[i].f[cols[j]];
                scores<<v<<" ";
                if(i<U && i%3==rival)q.push_back(v);
            }
            sort(q.begin(),q.end());
            scores<<"\n";
            weights<<q[927]<<" ";
            for(size_t j=0;j<w.size();j++)weights<<cols[j]<<" "<<w[j]<<" ";
            weights<<"\n";
        }
    }
    cerr<<lang<<" fit seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
