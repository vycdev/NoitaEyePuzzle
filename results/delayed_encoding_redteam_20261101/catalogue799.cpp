#include <algorithm>
#include <array>
#include <chrono>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using V=vector<int>;using VV=vector<V>;
VV matchings(V xs,int j){VV out;function<void(int,V,V)> rec=[&](int at,V used,V pairs){if((int)pairs.size()==2*j){out.push_back(pairs);return;}for(int x=at;x<(int)xs.size();x++)if(!used[x])for(int y=x+1;y<(int)xs.size();y++)if(!used[y]){V u=used,v=pairs;u[x]=u[y]=1;v.push_back(xs[x]);v.push_back(xs[y]);rec(x+1,u,v);}};rec(0,V(xs.size()),{});return out;}
string digits(V x){string z;for(int a:x)z+=char('0'+a);return z;}
string canon(V x){V labels(8,-1);int next=0;for(int &v:x){if(labels[v]<0)labels[v]=next++;v=labels[v];}return digits(x);}
int main(int argc,char**argv){cerr<<"799_PHYSICAL_ENTRY\n";if(argc!=9)return 2;int n=stoi(argv[1]),a=stoi(argv[2]),k=stoi(argv[3]),d=stoi(argv[4]),mode=stoi(argv[6]);char law=argv[5][0];string path=argv[7];int limit=stoi(argv[8]);VV banks;if(law=='R'){V b;for(int x=0;x<n-1;x+=2)b.push_back(x);banks.push_back(b);}else if(k%2==0){for(int mask=0;mask<(1<<n);mask++){V b;bool ok=true;for(int x=0;x<n;x++)if(mask>>x&1){b.push_back(x);if(mask>>((x+1)%n)&1)ok=false;}if(ok&&(int)b.size()==a)for(int s=0;s<a;s++){V q;for(int t=0;t<a;t++)q.push_back(b[(s+t)%a]);banks.push_back(q);}}}
map<string,unsigned long long> counts;map<string,string>witness;unsigned long long keycount=0,textcount=0;int bi=0;
for(V B:banks){V read=B;if(law=='R'){read.clear();for(int j=0;j<a;j++)read.push_back(2*j);}V X=B;sort(X.begin(),X.end());V Y;for(int x=0;x<n;x++)if(find(B.begin(),B.end(),x)==B.end())Y.push_back(x);int jx=law=='R'?int((X.size()/2)*double(k)/(n/2)+.5):k/2;VV opts;for(V x:matchings(X,jx))for(V y:matchings(Y,k-jx)){V T(n);iota(T.begin(),T.end(),0);V pairs=x;pairs.insert(pairs.end(),y.begin(),y.end());for(int t=0;t<(int)pairs.size();t+=2)swap(T[pairs[t]],T[pairs[t+1]]);for(int &v:T)v=(v+1)%n;opts.push_back(T);}
VV acts(a);function<void(int)> keys=[&](int letter){if(letter<a){for(V U:opts){acts[letter]=U;keys(letter+1);}return;}if(limit&&keycount>=(unsigned)limit)return;keycount++;
VV pt(2);pt[0].resize(5);pt[1].resize(2);function<void(int)> texts=[&](int t){if(t<7){for(int x=0;x<a;x++){if(t==5&&x!=pt[0][0])continue;if(t==6&&x==pt[0][1])continue;if(t<5)pt[0][t]=x;else pt[1][t-5]=x;texts(t+1);}return;}textcount++;V ct,flat=pt[0];flat.insert(flat.end(),pt[1].begin(),pt[1].end());for(V body:pt){V deck(n),hist;iota(deck.begin(),deck.end(),0);for(int j:body){int shift=0;for(int z=max(0,(int)hist.size()-d);z<(int)hist.size();z++)shift+=hist[z]+1;int site=(law=='R'?B:read)[(j+shift)%(law=='R'?B.size():a)];if(mode==0)ct.push_back(deck[site]);else ct.push_back(find(deck.begin(),deck.end(),site)-deck.begin());int old=(int)hist.size()-d;V U(n);if(old<0){for(int x=0;x<n;x++)U[x]=(x+1)%n;}else U=acts[hist[old]];V next(n);if(mode==0){for(int x=0;x<n;x++)next[x]=deck[U[x]];}else{for(int card=0;card<n;card++)next[card]=find(U.begin(),U.end(),deck[card])-U.begin();}deck=next;hist.push_back(j);}}
string c=canon(ct),key=c+"/"+digits(flat);counts[key]++;if(!witness.count(key)){string w=digits(B)+":"+digits(read);for(V U:acts)w+=":"+digits(U);w+=":"+digits(ct);witness[key]=w;}};texts(0);};keys(0);bi++;}
ofstream out(path);for(auto [key,count]:counts)out<<key<<"\t"<<count<<"\t"<<witness[key]<<"\n";cout<<"{\"base_keys\":"<<keycount<<",\"pairs\":"<<textcount<<",\"projected_pairs\":"<<counts.size()<<",\"banks\":"<<banks.size()<<"}\n";
}
