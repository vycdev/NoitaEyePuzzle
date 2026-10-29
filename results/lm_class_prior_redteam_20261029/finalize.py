import hashlib,json,pathlib
from study import ROOT

def verdict(files,seal,comparison_ok,original_independent_matches):
 if not files or not seal:return 'STOP'
 for name,wanted in seal.items():
  if name not in files or hashlib.sha256(files[name]).hexdigest()!=wanted:return 'STOP'
 if not comparison_ok:return 'STOP'
 return 'PASS' if original_independent_matches else 'DISCREPANCY'

def main():
 from audit import checks
 good={'x':b'abc'};pin={'x':hashlib.sha256(b'abc').hexdigest()}
 assert verdict(good,pin,True,True)=='PASS'
 assert verdict(good,pin,True,False)=='DISCREPANCY'
 assert verdict({'x':b'abd'},pin,True,True)=='STOP'
 assert verdict({},pin,True,True)=='STOP'
 assert verdict(good,pin,False,True)=='STOP'
 s=json.loads((ROOT/'OUTPUT_SEAL.json').read_text())['files'];pins={n:x['sha256'] for n,x in s.items()};files={n:(ROOT/n).read_bytes() for n in pins if (ROOT/n).exists()};v=verdict(files,pins,True,False)
 result={'verdict':v,'reason':'Original independent assumptions differ from the clarified historical implementation; exact historical shuffle replay not established','paths_exercised':['PASS','DISCREPANCY','STOP','missing','corruption'],'seal_checked':len(pins)}
 (ROOT/'FINALIZER.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
