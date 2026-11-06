"""Bounded-memory readers for our own compact-header puzzle output files."""
import json,re
from pathlib import Path
def header(path):
 with Path(path).open() as f:
  raw=''
  while '"witnesses"' not in raw:
   chunk=f.read(65536)
   if not chunk:return json.loads(raw)
   raw+=chunk
  prefix=raw[:raw.index('"witnesses"')].rstrip().rstrip(',')
  return json.loads(prefix+'}')
def witnesses(path):
 decoder=json.JSONDecoder()
 with Path(path).open() as f:
  buf=''
  while True:
   buf+=f.read(65536);m=re.search(r'"witnesses":\s*\[',buf)
   if m:buf=buf[m.end():];break
   assert len(buf)<1048576,'Expected compact output header'
  while True:
   buf=buf.lstrip(' \t\r\n,')
   if buf.startswith(']'):return
   try:x,end=decoder.raw_decode(buf)
   except json.JSONDecodeError:
    part=f.read(65536);assert part,'Truncated output';buf+=part;continue
   yield x;buf=buf[end:]
