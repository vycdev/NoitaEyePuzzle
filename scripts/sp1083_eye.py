from sp1083_engine import *
def load_eye():
 # This function is called only after a pushed per-arm Eye freeze or the two
 # explicitly authorized fixed-restriction controls. No access at import.
 candidates=['results/redteam_invariant_1065_20261105/generated/packet1065.json','results/eye_framing_redteam_959_20261103/generated/EYE_INPUT.json']
 for rel in candidates:
  p=ROOT/rel
  if p.exists():
   raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA;return json.loads(raw)['ciphertext'],dict(source_path=str(p),packet_sha256=PACKET_SHA)
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08';source=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[source[n]['values'][1:]for n in names];assert hashlib.sha256((json.dumps(dict(ciphertext=ct),sort_keys=True,indent=2)+'\n').encode()).hexdigest()==PACKET_SHA;return ct,dict(source='publiccanonical933fallback',packet_sha256=PACKET_SHA)
