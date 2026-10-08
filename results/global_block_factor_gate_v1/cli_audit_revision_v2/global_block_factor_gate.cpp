#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <vector>

using namespace std;
static const array<array<int,3>,6> PERMS = {{{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}}};
struct Pos { array<int,3> src; vector<int> vars; };

static vector<int> parse_csv(const string& s) {
  vector<int> v; string t; stringstream ss(s);
  while (getline(ss,t,',')) { if (!t.empty()) v.push_back(stoi(t)); }
  return v;
}
static array<int,3> digits(int x) { return {x/25,(x/5)%5,x%5}; }
static int symbol(int a,int b,int c) { return 25*a+5*b+c; }
static string axis_name(const vector<int>& vars, const vector<int>& axes) {
  string s; for (size_t i=0;i<vars.size();++i) { if(i) s += ';'; s += to_string(vars[i])+":"+to_string(axes[i]); } return s;
}

int main(int argc,char**argv) {
  if(argc!=5) { cerr<<"usage: checker INPUT.txt B_csv CAP OUTPUT_PREFIX\n"; return 2; }
  ifstream in(argv[1]); if(!in) { cerr<<"cannot open input\n"; return 2; }
  string line; if(!getline(in,line)) return 2; auto lens=parse_csv(line);
  if(lens.empty() || lens.size()>8) { cerr<<"need 1..8 bodies\n"; return 2; }
  vector<vector<int>> bodies(lens.size());
  for(size_t b=0;b<lens.size();++b) {
    if(!getline(in,line)) { cerr<<"missing body line\n"; return 2; }
    bodies[b]=parse_csv(line); if((int)bodies[b].size()!=lens[b]) { cerr<<"body length mismatch at "<<b<<"\n"; return 2; }
    for(int x:bodies[b]) if(x<0||x>124) { cerr<<"value outside 0..124\n"; return 2; }
  }
  vector<int> Bs=parse_csv(argv[2]); const int cap=stoi(argv[3]);
  ofstream summary(string(argv[4])+".summary.tsv"), witnesses(string(argv[4])+".witness.tsv");
  summary<<"B\tdigits\tcomplete_blocks\toutputs\tgroups\tbound\tbound_group_body_sets\tbound_group_minimizers\tcap\tdecision\n";
  witnesses<<"B\tgroup_bodies_zero_based\tgroup_min_support\taxis_assignment_perm_ids\tsupport_symbols\toutput_vector\n";
  vector<array<int,3>> plain(bodies.size()*0); // keep the body-order construction explicit below
  vector<array<int,3>> transformed;
  vector<int> digit_body; vector<array<int,3>> bodydigits;
  for(size_t b=0;b<bodies.size();++b) for(int x:bodies[b]) {
    auto d=digits(x); bodydigits.push_back(d); for(int k=0;k<3;++k) digit_body.push_back((int)b);
  }
  const int D=(int)digit_body.size();
  for(int B:Bs) {
    if(B<=0) { cerr<<"B must be positive\n"; return 2; }
    int n=(D/(3*B))*(3*B); // drop only the global trailing incomplete block
    map<vector<int>,vector<int>> grouped;
    vector<Pos> positions;
    for(int start=0;start<n;start+=3*B) for(int j=0;j<B;++j) {
      Pos p; p.src={start+j,start+B+j,start+2*B+j};
      for(int q:p.src) p.vars.push_back(digit_body[q]);
      sort(p.vars.begin(),p.vars.end()); p.vars.erase(unique(p.vars.begin(),p.vars.end()),p.vars.end());
      grouped[p.vars].push_back((int)positions.size()); positions.push_back(p);
    }
    int bound=0; vector<string> boundVars,boundAxes;
    for(const auto& kv:grouped) {
      const auto& vars=kv.first; const auto& inds=kv.second;
      vector<int> axes(vars.size(),0), bestaxes; vector<int> bestvec; int best=INT32_MAX;
      function<void(int)> rec=[&](int at) {
        if(at==(int)vars.size()) {
          vector<int> vec; set<int> supp; vec.reserve(inds.size());
          for(int pi:inds) {
            const Pos& p=positions[pi]; array<int,3> od{};
            for(int k=0;k<3;++k) {
              int q=p.src[k], bi=digit_body[q], triple=q/3, slot=q%3;
              auto it=lower_bound(vars.begin(),vars.end(),bi)-vars.begin();
              int in_slot=PERMS[axes[it]][slot]; od[k]=bodydigits[triple][in_slot];
            }
            int v=symbol(od[0],od[1],od[2]); vec.push_back(v); supp.insert(v);
          }
          if((int)supp.size()<best) { best=(int)supp.size(); bestaxes=axes; bestvec=vec; }
          return;
        }
        for(int a=0;a<6;++a) { axes[at]=a; rec(at+1); }
      };
      rec(0);
      string names, syms, vecs;
      for(size_t i=0;i<vars.size();++i) { if(i) names+=','; names+=to_string(vars[i]); }
      string axis=axis_name(vars,bestaxes);
      if(best>bound) { bound=best; boundVars.clear(); boundAxes.clear(); }
      if(best==bound) { boundVars.push_back(names); boundAxes.push_back(axis); }
      set<int> ss(bestvec.begin(),bestvec.end());
      for(int v:ss) { if(!syms.empty()) syms+=','; syms+=to_string(v); }
      for(int v:bestvec) { if(!vecs.empty()) vecs+=','; vecs+=to_string(v); }
      witnesses<<B<<'\t'<<names<<'\t'<<best<<'\t'<<axis_name(vars,bestaxes)<<'\t'<<syms<<'\t'<<vecs<<'\n';
    }
    int decision=bound>cap;
    string vg,axg;
    for(size_t i=0;i<boundVars.size();++i) { if(i) { vg+=';'; axg+='|'; } vg+=boundVars[i]; axg+=boundAxes[i]; }
    summary<<B<<'\t'<<D<<'\t'<<(D/(3*B))<<'\t'<<positions.size()<<'\t'<<grouped.size()<<'\t'<<bound<<'\t'<<vg<<'\t'<<axg<<'\t'<<cap<<'\t'<<(decision?"EXCLUDED":"UNKNOWN_NOT_EXCLUDED")<<'\n';
    cerr<<"B="<<B<<" bound="<<bound<<" groups="<<grouped.size()<<" outputs="<<positions.size()<<"\n";
  }
  return 0;
}
