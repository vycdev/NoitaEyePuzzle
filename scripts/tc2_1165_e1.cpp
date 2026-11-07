// TC2 puzzle decoder E1: finite per-site bit-vectors and sparse local swap links.
#include <z3++.h>
#include "json.hpp"
#include <algorithm>
#include <chrono>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <vector>
#include <sys/resource.h>
#include <sys/time.h>
#include <signal.h>
#include <unistd.h>
#include <cstdlib>
using J=nlohmann::json;
using namespace z3;
using Clock=std::chrono::steady_clock;
using VI=std::vector<int>;
using VV=std::vector<VI>;
struct Node {expr x; std::vector<expr> after; int known; Node(expr x_,std::vector<expr> a_,int k):x(x_),after(a_),known(k){}};
static int defect(const VI&p){std::vector<bool>seen(p.size());int c=0;for(unsigned i=0;i<p.size();i++)if(!seen[i]){c++;for(int j=i;!seen[j];j=p[j])seen[j]=true;}return int(p.size())-c;}
static VV canonical(VI p){VV t;for(int j=int(p.size())-1;j>0;j--)if(p[j]!=j){int i=std::find(p.begin(),p.end(),j)-p.begin();if(i>=j)throw std::runtime_error("canonical endpoint");std::swap(p[i],p[j]);t.push_back({i,j});}std::reverse(t.begin(),t.end());return t;}
static int report_fd=-1;
static void self_report(int){struct rusage u{};getrusage(RUSAGE_SELF,&u);char b[40];unsigned long long z=u.ru_maxrss;int j=38;b[j]='\n';do{b[--j]='0'+z%10;z/=10;}while(z);write(report_fd,b+j,39-j);}
int main(int argc,char**argv){
  if(const char* hb=getenv("TC2_1165_CHILD_SELF_REPORT");hb&&std::string(hb)=="1"){
    report_fd=atoi(getenv("TC2_1165_REPORT_FD"));signal(SIGALRM,self_report);struct itimerval t{};t.it_value.tv_usec=50000;t.it_interval.tv_sec=2;setitimer(ITIMER_REAL,&t,nullptr);
  }
  if(argc!=3)return 2;
  bool as_limit=false, data_limit=false; // macOS: own-child libproc supervisor, no setrlimit.
  auto start=Clock::now();auto elapsed=[&](){return std::chrono::duration<double>(Clock::now()-start).count();};
  std::string output=argv[2];J packet;std::ifstream(argv[1])>>packet;
  int n=packet.value("n",83),a=packet.value("a",27),rad=packet.value("radius",2);double cap=packet.at("cap");
  VV ct=packet.at("ciphertext").get<VV>();J crib=packet.value("crib",J::array());bool mutant=packet.value("disable_no_double",false),enumerate=packet.value("enumerate_all",false);
  J progress={{"os_address_limit_set",as_limit},{"os_data_limit_set",data_limit},{"allocation_cap_MiB",5000},{"phase","precheck"},{"nodes",nullptr},{"nodes_available",false},{"names_fixed_certified",0},{"actions_fixed_certified",1},{"endpoint_entries_fixed_certified",n},{"distinct_emission_constraints",0},{"path_updates",0},{"fixing_scope","Explicit reset facts plus whole-value inferred SAT units; certified lower bounds, not all bit-level or entailed fixed values."}};
  auto checkpoint=[&](){struct rusage usage{};getrusage(RUSAGE_SELF,&usage);progress["peak_rss_bytes"]=usage.ru_maxrss;progress["memory_cap_MiB"]=6144;progress["elapsed_seconds"]=elapsed();std::ofstream(output+".progress.json")<<progress.dump(2)<<"\n";};
  auto finish=[&](std::string status,std::string reason,J keys=J::array(),bool complete=false){checkpoint();J r={{"status",status},{"reason",reason},{"keys",keys},{"complete",complete},{"seconds",elapsed()},{"nodes",progress["nodes"]},{"progress",progress}};std::ofstream(output)<<r.dump(2)<<"\n";std::cout<<J({{"status",status},{"seconds",elapsed()},{"nodes",progress["nodes"]},{"witnesses",keys.size()}}).dump()<<std::endl;};
  try{
    if(!mutant)for(auto&row:ct)for(unsigned i=1;i<row.size();i++)if(row[i]==row[i-1]){finish("UNSAT","PROVED_ADJACENT_DOUBLE",J::array(),true);return 0;}
    int bw=1,aw=1,cw=1;while((1<<bw)<n)bw++;while((1<<aw)<a)aw++;while((1<<cw)<=rad)cw++;
    set_param("memory_max_size",5000);context c;solver s=(tactic(c,"simplify") & tactic(c,"propagate-values") & tactic(c,"bit-blast") & tactic(c,"simplify") & tactic(c,"sat")).mk_solver();s.set("random_seed",0u);s.set("threads",1u);s.set("max_memory",5000u);
    auto bv=[&](int v){return c.bv_val(v,bw);};auto av=[&](int v){return c.bv_val(v,aw);};auto cv=[&](int v){return c.bv_val(v,cw);};
    VI rs;for(int x=0;x<a;x++)rs.push_back(n==83&&a==27?3*x:n*x/a);
    std::vector<expr>q,D;std::vector<std::vector<expr>>U,V;expr_vector qq(c);
    for(int y=0;y<n;y++){q.push_back(c.bv_const(("q"+std::to_string(y)).c_str(),bw));qq.push_back(q.back());if(n<(1<<bw))s.add(ult(q.back(),bv(n)));}for(int y=0;y<n;y++)for(int z=y+1;z<n;z++)s.add(q[y]!=q[z]);
    std::string naming_model=packet.value("naming_model",std::string("FREE"));
    if(naming_model=="BLOCK3")for(int y=0;y<n;y++){int lo=3*(y/3),hi=std::min(n,lo+3);s.add(uge(q[y],bv(lo)));if(hi<(1<<bw))s.add(ult(q[y],bv(hi)));}
    else if(naming_model!="FREE")throw std::runtime_error("unknown naming model");
    for(int x=0;x<a;x++){
      D.push_back(c.bv_const(("d"+std::to_string(x)).c_str(),cw));expr_vector legal_d(c);for(int d=0;d<=std::min(rad,n-1);d+=2)legal_d.push_back(D.back()==cv(d));s.add(mk_or(legal_d));
      if(x==0)s.add(D.back()==cv(0));
      U.emplace_back();V.emplace_back();
      for(int k=0;k<rad;k++){
        U.back().push_back(c.bv_const(("u"+std::to_string(x)+"_"+std::to_string(k)).c_str(),bw));V.back().push_back(c.bv_const(("v"+std::to_string(x)+"_"+std::to_string(k)).c_str(),bw));
        expr u=U[x][k],v=V[x][k];expr bounded=n<(1<<bw)?ult(v,bv(n)):c.bool_val(true);
        s.add(ite(ult(cv(k),D[x]),ult(u,v)&&bounded,(u==bv(0))&&(v==bv(0))));
        if(k)s.add(implies(ult(cv(k),D[x]),ult(V[x][k-1],v)));
      }
      if(!mutant)for(int r:rs){expr p=bv(r);for(int k=rad-1;k>=0;k--)p=ite(p==U[x][k],V[x][k],ite(p==V[x][k],U[x][k],p));s.add(p!=bv((rs[x]+n-1)%n));}
    }
    J fk=packet.value("fixed_key",J::object());J fq=fk.contains("q")?fk["q"]:packet.value("fixed_q",J());J ft=fk.contains("T")?fk["T"]:packet.value("fixed_T",J());
    if(!fq.is_null()){VI v=fq.get<VI>();for(int y=0;y<n;y++)s.add(q[y]==bv(v[y]));progress["names_fixed_certified"]=n;}
    if(!ft.is_null()){VV tables=ft.get<VV>();for(int x=0;x<a;x++){VV tape=canonical(tables[x]);s.add(D[x]==cv(tape.size()));for(int k=0;k<rad;k++){int u=k<int(tape.size())?tape[k][0]:0,v=k<int(tape.size())?tape[k][1]:0;s.add(U[x][k]==bv(u));s.add(V[x][k]==bv(v));}}progress["actions_fixed_certified"]=a;progress["endpoint_entries_fixed_certified"]=a*n;}
    std::map<std::string,int>known;std::set<int>reset_names;
    for(unsigned b=0;b<ct.size();b++){std::string prefix;for(unsigned t=0;t<ct[b].size();t++){prefix+=std::to_string(ct[b][t])+",";if(b<crib.size()&&t<crib[b].size()&&!crib[b][t].is_null()){int x=crib[b][t];if(known.count(prefix)&&known[prefix]!=x){finish("UNSAT","RESET_HISTORY_CRIB_CONFLICT",J::array(),true);return 0;}known[prefix]=x;if(t==0)reset_names.insert(ct[b][0]);}}}
    progress["names_fixed_certified"]=std::max(progress["names_fixed_certified"].get<int>(),int(reset_names.size()));
    auto select=[&](const std::vector<expr>&tab,const expr&x){if(x.is_numeral())return tab[x.get_numeral_uint()];expr p=tab.back();for(int j=a-2;j>=0;j--)p=ite(x==av(j),tab[j],p);return p;};
    auto shift_by=[&](const expr&p,int by){by%=n;if(!by)return p;return ite(uge(p,bv(n-by)),p-bv(n-by),p+bv(by));};
    std::vector<expr>reader_table;for(int r:rs)reader_table.push_back(bv(r));
    // Initial finite deck is the identity in card-origin coordinates.
    auto gather=[&](const std::vector<expr>&tab,const expr&site){
      if(site.is_numeral())return tab[site.get_numeral_uint()];
      expr z=tab.back();for(int p=n-2;p>=0;p--)z=ite(site==bv(p),tab[p],z);return z;
    };
    std::vector<expr> initial;for(int p=0;p<n;p++)initial.push_back(bv(p));
    std::vector<Node>nodes;std::map<std::string,int>ids;std::vector<VI>body_nodes;long long updates=0;
    for(unsigned b=0;b<ct.size();b++){
      std::string prefix;VI body;std::vector<expr> before=initial;
      for(unsigned t=0;t<ct[b].size();t++){
        int y=ct[b][t];prefix+=std::to_string(y)+",";
        if(!ids.count(prefix)){
          int kx=known.count(prefix)?known[prefix]:-1;expr x=kx>=0?av(kx):c.bv_const(("letter"+std::to_string(nodes.size())).c_str(),aw);
          if(kx<0&&a<(1<<aw))s.add(ult(x,av(a)));
          s.add(gather(before,shift_by(select(reader_table,x),t))==q[y]);
          std::vector<expr> su,sv,cu,cvv;
          auto local_read=[&](const expr&site){
            expr z=gather(before,site);
            for(unsigned k=0;k<su.size();k++)z=ite(site==su[k],cvv[k],ite(site==sv[k],cu[k],z));
            return z;
          };
          if(kx!=0)for(int k=0;k<rad;k++){
            std::vector<expr>us,vs;for(int j=0;j<a;j++){us.push_back(U[j][k]);vs.push_back(V[j][k]);}
            expr u=shift_by(select(us,x),t+1),v=shift_by(select(vs,x),t+1);
            expr old_u=c.bv_const(("local_u"+std::to_string(nodes.size())+"_"+std::to_string(k)).c_str(),bw);
            expr old_v=c.bv_const(("local_v"+std::to_string(nodes.size())+"_"+std::to_string(k)).c_str(),bw);
            s.add(old_u==local_read(u));s.add(old_v==local_read(v));
            su.push_back(u);sv.push_back(v);cu.push_back(old_u);cvv.push_back(old_v);updates++;
          }
          std::vector<expr>state;
          if(su.empty())state=before;
          else for(int p=0;p<n;p++){
            expr z=before[p];for(unsigned k=0;k<su.size();k++)z=ite(bv(p)==su[k],cvv[k],ite(bv(p)==sv[k],cu[k],z));
            expr next=c.bv_const(("clock"+std::to_string(nodes.size())+"_site"+std::to_string(p)).c_str(),bw);
            s.add(next==z);state.push_back(next);
          }
          ids[prefix]=nodes.size();nodes.emplace_back(x,state,kx);
          if(nodes.size()%16==0){progress["phase"]="building";progress["distinct_emission_constraints"]=nodes.size();progress["local_swap_links"]=updates;checkpoint();if(elapsed()>cap){finish("CAPPED","CLOCK_STATE_CONSTRUCTION_DEADLINE");return 0;}}
        }
        int id=ids[prefix];body.push_back(id);before=nodes[id].after;
      }
      body_nodes.push_back(body);
    }
    progress["phase"]="checking";progress["distinct_emission_constraints"]=nodes.size();progress["local_swap_links"]=updates;progress["assertions"]=s.assertions().size();checkpoint();J keys=J::array();int checks=0;
    while(true){
      double remaining=cap-elapsed();if(remaining<=0){finish("CAPPED","SOLVER_BUDGET_EXHAUSTED",keys);return 0;}s.set("timeout",std::max(1u,unsigned(remaining*1000)));checks++;check_result r=s.check();
      stats st=s.statistics();J statistics=J::object();bool count_available=false;for(unsigned i=0;i<st.size();i++){std::string k=st.key(i);if(st.is_uint(i))statistics[k]=st.uint_value(i);else if(st.is_double(i))statistics[k]=st.double_value(i);if(k=="sat decisions"||k=="decisions"){progress["nodes"]=statistics[k];count_available=true;}}
      progress["nodes_available"]=count_available;progress["statistics"]=statistics;progress["checks"]=checks;progress["phase"]="check_returned";progress["z3_result"]=r==sat?"sat":r==unsat?"unsat":"unknown";checkpoint();
      // Whole-value unit facts only; no transient decision trail is counted.
      try{
        std::map<unsigned,std::string>targets;for(int y=0;y<n;y++)targets[q[y].id()]="n"+std::to_string(y);
        for(int x=1;x<a;x++)for(int k=0;k<rad;k++){targets[U[x][k].id()]="e"+std::to_string(x)+"u"+std::to_string(k);targets[V[x][k].id()]="e"+std::to_string(x)+"v"+std::to_string(k);}
        Z3_ast_vector units=Z3_solver_get_units(c,s);Z3_ast_vector_inc_ref(c,units);std::set<std::string>fixed;unsigned size=Z3_ast_vector_size(c,units);
        for(unsigned i=0;i<size;i++){expr eq(c,Z3_ast_vector_get(c,units,i));if(eq.is_eq())for(int j=0;j<2;j++){expr v=eq.arg(j),h=eq.arg(1-j);if(targets.count(v.id())&&h.is_numeral())fixed.insert(targets[v.id()]);}}
        Z3_ast_vector_dec_ref(c,units);int nm=0,na=1;for(auto&name:fixed)if(name[0]=='n')nm++;
        for(int x=1;x<a;x++){bool full=true;for(int k=0;k<rad;k++)full=full&&fixed.count("e"+std::to_string(x)+"u"+std::to_string(k))&&fixed.count("e"+std::to_string(x)+"v"+std::to_string(k));if(full)na++;}
        progress["names_fixed_certified"]=std::max(progress["names_fixed_certified"].get<int>(),nm);progress["actions_fixed_certified"]=std::max(progress["actions_fixed_certified"].get<int>(),na);progress["endpoint_entries_fixed_certified"]=progress["actions_fixed_certified"].get<int>()*n;progress["root_unit_audit"]={{"available",true},{"units",size},{"whole_naming_values",nm},{"fully_fixed_unknown_actions",na-1}};checkpoint();
      }catch(const exception&e){progress["root_unit_audit"]={{"available",false},{"reason",e.msg()}};checkpoint();}
      if(r==unknown){finish("CAPPED",s.reason_unknown(),keys);return 0;}
      if(r==unsat){finish(keys.empty()?"UNSAT":"SAT","EXHAUSTED",keys,true);return 0;}
      model m=s.get_model();auto value=[&](const expr&e){return int(m.eval(e,true).get_numeral_uint());};VI naming;for(auto&e:q)naming.push_back(value(e));VV T(a),pt;
      for(int x=0;x<a;x++){T[x].resize(n);std::iota(T[x].begin(),T[x].end(),0);for(int k=0;k<rad;k++)std::swap(T[x][value(U[x][k])],T[x][value(V[x][k])]);if(defect(T[x])%2||defect(T[x])>rad)throw std::runtime_error("endpoint legality");if(!mutant)for(int rr:rs)if((T[x][rr]+1)%n==rs[x])throw std::runtime_error("no-double legality");}
      for(auto&row:body_nodes){VI text;for(int id:row)text.push_back(value(nodes[id].x));pt.push_back(text);}
      // Complete-key physical replay before any key is emitted.
      for(unsigned b=0;b<ct.size();b++){VI deck(n);for(int y=0;y<n;y++)deck[naming[y]]=y;for(unsigned t=0;t<ct[b].size();t++){int x=pt[b][t];if(deck[rs[x]]!=ct[b][t])throw std::runtime_error("physical re-encryption mismatch");VI next(n);for(int p=0;p<n;p++)next[p]=deck[(T[x][p]+1)%n];deck=next;}}
      keys.push_back(J{{"T",T},{"q",naming},{"plaintext",pt}});if(!enumerate){finish("SAT","COMPLETE_PHYSICALLY_VERIFIED_KEY",keys,false);return 0;}
      expr_vector block(c);for(auto&e:q)block.push_back(e!=m.eval(e,true));for(int x=1;x<a;x++)for(int k=0;k<rad;k++){block.push_back(U[x][k]!=m.eval(U[x][k],true));block.push_back(V[x][k]!=m.eval(V[x][k],true));}s.add(mk_or(block));
    }
  }catch(const exception&e){finish("ERROR",e.msg());return 1;}catch(const std::exception&e){finish("ERROR",e.what());return 1;}
}
