"""Restore task-local Python when the owner's shared interpreter link is broken.

Run with /usr/bin/python3 -B scripts/as1325_bootstrap.py. This does not modify
the shared venv; set PYTHONPATH to its existing Python3.12 site-packages.
"""
import hashlib,json,pathlib,tarfile,urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1];G=ROOT/'generated/as1325'
URL='https://github.com/astral-sh/python-build-standalone/releases/download/20261110/cpython-3.12.16%2B20261110-aarch64-apple-darwin-install_only_stripped.tar.gz'
SHA='2f11b8aa3726bdbd87dd9eb76568412faddf4f47e26913fa45d6a2e424972acd'
def main():
 G.mkdir(parents=True,exist_ok=True);p=G/'python.tar.gz'
 if not p.exists():urllib.request.urlretrieve(URL,p)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==SHA
 if not(G/'python/bin/python3').exists():
  with tarfile.open(p)as t:
   if hasattr(tarfile,'data_filter'):t.extractall(G,filter='data')
   else:t.extractall(G)
 print(G/'python/bin/python3')
if __name__=='__main__':main()
