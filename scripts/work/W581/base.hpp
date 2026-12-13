#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
#include <unordered_map>
using namespace std;
using B=unsigned char;
using V=vector<B>;
using Run=array<V,5>;
const string D="generated/work_W581/",O="results/work/W581/";
const auto start=chrono::steady_clock::now();
double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
struct Book {
    vector<Run> runs;
    vector<vector<vector<int>>> lengths;
    Book(int id){
        ifstream f(D+"b"+to_string(id),ios::binary);
        assert(f);
        for(int r=0;r<50;r++){
            int l=f.get(); l+=256*f.get();
            int n=0;
            auto &lines=lengths.emplace_back();
            while(l--){
                int k=f.get(); assert(k>0);
                auto &w=lines.emplace_back();
                while(k--){int a=f.get();assert(a>0);w.push_back(a);n+=a;}
            }
            Run &a=runs.emplace_back();
            for(auto &s:a){s.resize(n);f.read((char*)s.data(),n);}
            assert(f);
            // Compare each word directly against every earlier one on its line.
            Run alt;
            int p=0;
            for(auto &w:lines){
                int first=p;
                for(int j=0;j<int(w.size());j++){
                    bool one=false,two=false;
                    int q=first;
                    for(int i=0;i<j;i++){
                        if(a[0][q]==a[0][p]){
                            one=true;
                            if(min(w[i],w[j])>=2 && a[0][q+1]==a[0][p+1])two=true;
                        }
                        q+=w[i];
                    }
                    for(int i=0;i<w[j];i++,p++){
                        for(int m=0;m<5;m++){
                            bool tag=m && (m>2?two:one) && (!(m%2)||!i);
                            B x=a[0][p]+32*tag;
                            assert(x==a[m][p]);
                            // After a flagged token the next flag must be off.
                            alt[m].push_back(x+64*(p && alt[m].back()==x));
                        }
                    }
                }
            }
            for(int m=0;m<5;m++){
                V &s=a[m];
                for(int i=0;i<n;){
                    int j=i+1;
                    while(j<n && s[j]==s[i])j++;
                    for(int k=i+1;k<j;k+=2)s[k]+=64;
                    i=j;
                }
                assert(s==alt[m]);
            }
        }
        assert(f.get()==EOF);
    }
};
V readq(istream &f,int n=0){
    if(!n)f>>n;
    V a(n);
    for(B &x:a){int y;f>>y;assert(f&&y>=0&&y<83);x=y;}
    return a;
}
vector<V> eyes(){
    ifstream f(D+"queries");
    vector<V> ans(9);for(auto &a:ans)a=readq(f);return ans;
}
