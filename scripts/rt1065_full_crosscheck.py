"""Full-domain synthetic verification, never a second Eye call."""
from rt1065_decode_v3 import *
clock('full_domain_crosscheck_start')
p=G.parent/'v2/decode/price_full.txt';tokens=p.read_text().split();pos=1;cipher=[]
for _ in range(int(tokens[0])):
    n=int(tokens[pos]);pos+=1;cipher.append(list(map(int,tokens[pos:pos+n])));pos+=n
reference=read(G.parent/'v2/decode/price_full.json');actual,call=solve(cipher,'crosscheck_v2_price_full')
for field in ['legal_keys','first_key','text','unique_plaintext']:assert actual[field]==reference[field],field
write(R/'FULL_DOMAIN_CROSSCHECK1065.json',dict(status='PASS',nominal_keys=DOMAIN,reference=pin(G.parent/'v2/decode/price_full.json'),source_packet=pin(p),reference_method='Explicit enumeration of every paid2^24 reset rank',checked_method='Exact disjoint reset-domain census and bounded base6 count',checked_call=call,legal_keys=actual['legal_keys'],selected_text_identical=True,scope='Previously generated random synthetic packet only; no Eye input or historical plaintext read; no Eye decoder replay.'))
clock('full_domain_crosscheck_checkpoint',legal_keys=actual['legal_keys'])
