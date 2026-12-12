"""Run independent products and certificate on development only."""
import time
from draws import *
import certificate
start=time.process_time()
books,_,_=sources()
cases=generate(books,'development',False)
ids,wires=deck(cases,'development')
previous=read(OUT/'development.json')['cases']
outputs=[previous[i]['results'][j] for i,j in ids]
checks=certificate.certify(wires,outputs,[None if j else cases[i] for i,j in ids],books)
assert all(o['exact_agreement'] and o['verified'] for o in checks)
print([(r['distinct'],r['letters'],len(r['residuals'])) for r in checks])
write(OUT/'exact.json',dict(cpu=time.process_time()-start,certificates=checks))
