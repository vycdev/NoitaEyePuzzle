import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent

def digest(path):
 b=path.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}

def check():
 seal=json.loads((P/'SEAL.json').read_text())
 for name,pin in seal['files'].items(): assert digest(P/name)==pin,name
