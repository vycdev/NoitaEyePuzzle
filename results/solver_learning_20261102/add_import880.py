from pathlib import Path
D=Path(__file__).resolve().parent
s=(D/'PIN.cpp').read_text()
s=s.replace('string inputname;','bool import_enabled=true; uint64_t packet_namespace=0;string inputname;')
s=s.replace('Solver z;z.readinput(inputname);','Solver z;z.import_enabled=false;z.readinput(inputname);')
s=s.replace('inputname=name;ifstream f(name);','inputname=name;{ifstream raw(name,ios::binary);packet_namespace=1469598103934665603ULL;char c;while(raw.get(c)){packet_namespace^=(unsigned char)c;packet_namespace*=1099511628211ULL;}}ifstream f(name);')
s=s.replace('\n }\n void emit(const string &path,bool sat){','''
  if(import_enabled&&getenv("LEARNED_CLAUSES")){
   ifstream ng(getenv("LEARNED_CLAUSES"));uint64_t stamp;int count;ng>>stamp>>count;
   if(!ng||stamp!=packet_namespace)throw runtime_error("nogood packet namespace mismatch");
   for(int j=0;j<count;j++){int len;ng>>len;Reason r;for(int h=0;h<len;h++){Lit lit;ng>>lit[0]>>lit[1]>>lit[2];r.push_back(lit);}if(!ng)throw runtime_error("bad imported nogood");
    // Initial cuts carry all decisions; imported explanations must independently
    // reproduce a propagation conflict before entering the production database.
    start=chrono::steady_clock::now();if(!replay_conflict(r))throw runtime_error("imported nogood not certified; can delete legal key");nogoods.push_back(r);
   }
  }
 }
 void emit(const string &path,bool sat){''')
(D/'PIN.cpp').write_text(s)
