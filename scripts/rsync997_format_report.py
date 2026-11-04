"""Readable prose spacing while preserving exact identifiers, code and hashes."""
import re

def readable(text):
 text=text.replace('vsE2','vs E2').replace('andE3','and E3').replace('andA30','and A30')
 text=text.replace('E1[65]25 ->E2[77]0 and E3[71]25 ->W4[83]54','E1[65]=25 -> E2[77]=0 and E3[71]=25 -> W4[83]=54')
 text=text.replace('m1..82,q0..40,b0..82','`m=1..82, q=0..40, b=0..82`')
 protected=[]
 def alpha(n):
  s=''
  while True:
   s=chr(65+n%26)+s;n=n//26-1
   if n<0:return s
 def keep(m):
  protected.append(m.group());return '⟦'+alpha(len(protected)-1)+'⟧'
 pattern=r'`[^`]*`|\b[a-zA-Z_][a-zA-Z0-9_]*\.(?:py|cpp|h|json|md|jsonl)\b|(?:scripts|notes|results)/[^\s`|]+|\b[0-9a-f]{7,64}\b|\d{4}-\d{2}-\d{2}T[0-9:+-]+|\bTier[12]\b|\b[A-Z][A-Z0-9_/-]*\d[A-Z0-9_/-]*(?:\.[a-z]+)?|\b[pmqbckt][0-9]+'
 text=re.sub(pattern,keep,text)
 text=re.sub(r'(?<=[A-Za-z])(?=\d)|(?<=\d)(?=[A-Za-z])',' ',text)
 text=re.sub(r'(?<=\w)(?=⟦)|(?<=⟧)(?=\w)',' ',text)
 text=re.sub(r'([A-Za-z][.!?])(?=\d)',r'\1 ',text)
 text=re.sub(r'([;:])(?=\d)',r'\1 ',text)
 for i,value in enumerate(protected):text=text.replace('⟦'+alpha(i)+'⟧',value)
 return text
