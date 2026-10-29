from common import *
clock('1 before idea and toy freeze')
save('IDEA_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_toys=True,pins=[pin(OUT/f) for f in ['CATALOG.json','OVERLAP.json','TOY_PROTOCOL.json','laws.cjs','toy.cjs','encoders.cjs','public_readers.cjs']]))
clock('1 personas/catalogue checkpoint')
