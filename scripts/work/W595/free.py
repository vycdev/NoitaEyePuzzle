from solve import *
t=time.monotonic()
res=exact(csv_bodies(),1,target=17,seconds=15)
assert res['cover']
res.update(padded=verify(csv_bodies(),res['cover'],1,target=17),seconds=time.monotonic()-t)
save('free17',res)
