#pragma once
#include "common.h"
#include <tuple>

struct Event {int r,t[3];};
using Visit=vector<Event>;
struct Check {
    int length;
    int period[42]{},coord[42][83]{};
    Mask origins[42][3][83]{};
    int thresholds[3]={27,30,37};
    Check(int n=82):length(n) {
        if(n!=82) {thresholds[0]=2;thresholds[1]=3;thresholds[2]=4;}
        for(int d=1;d*2<n;d++) {
            int g=gcd(n,d);
            period[d]=n/g;
            for(int i=0;i<n;i++) {
                for(int pos=0;pos<period[d];pos++) if((pos*d)%n==i-i%g) coord[d][i]=pos;
                for(int k=0;k<3;k++) for(int p=0;p<thresholds[k];p++)
                    origins[d][k][(i+d*p)%n]|=one(i);
            }
        }
    }

    // One bit per tested size, if some starting point works. Check every
    // decision against a second algorithm using the largest empty arc.
    int status(const vector<int> &r,int d) const {
        if(r.empty()) { int all=0; for(int j=0;j<3;j++) if(period[d]>=thresholds[j]) all|=1<<j; return all; }
        Mask good[3]={one(length)-1,one(length)-1,one(length)-1};
        int g=length/period[d],residue=r[0]%g;
        bool oneOrbit=true;
        Mask used=0;
        for(int x:r) {
            for(int k=0;k<3;k++) good[k]&=origins[d][k][x];
            if(x%g!=residue) oneOrbit=false;
            used|=one(coord[d][x]);
        }
        int width=length+1;
        if(oneOrbit) {
            int first=-1,last=-1,largest=0;
            while(used) {
                int i=uint64_t(used)?__builtin_ctzll(used):64+__builtin_ctzll(used>>64);
                if(last>=0) largest=max(largest,i-last);
                else first=i;
                last=i;
                used&=used-1;
            }
            largest=max(largest,period[d]+first-last);
            width=period[d]+1-largest;
        }
        int answer=0;
        for(int j=0;j<3;j++) if(period[d]>=thresholds[j]) {
            assert((width<=thresholds[j])==bool(good[j]));
            if(good[j]) answer|=1<<j;
        }
        return answer;
    }

    int drifting(const Visit &data,int clock) const {
        vector<int> base;
        int ok=0;
        for(int v=0;v<(clock<0?1:length);v++) {
            base.clear();
            for(auto &e:data) {
                int x=clock<0?e.r:(e.r-(v*e.t[clock])%length+length)%length;
                base.push_back(x);
            }
            for(int d=1;2*d<length;d++) {
                ok|=status(base,d);
                if(ok==7) return ok;
            }
        }
        return ok;
    }

    int jump(const Visit &data) const {
        vector<int> per[9];
        for(auto &e:data) per[e.t[2]].push_back(e.r);
        int ok=0;
        for(int d=1;d*2<length;d++) {
            int common=7;
            for(auto &r:per) common&=status(r,d);
            ok|=common;
        }
        return ok;
    }
};

