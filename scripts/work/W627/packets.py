from trial import books, load, MENU, ring, L, BULK
from itertools import combinations
def emit(tag,rows,period,driver='-',feedback='-'):
    print(tag,len(rows),period,driver,feedback,file=f)
    for row in rows:
        print(len(row),*row,file=f)
with (BULK/'in.txt').open('w') as f:
    for lang,book in zip(['EN','FI'],books()):
        for i in [0,1,4,5,40,41,44,45]:
            key = MENU[i]
            rows = [ring(text[:n-1],key,True)[0] for text,n in zip(book,L)]
            emit(lang+str(i),rows,0,key[0][::key[2]],key[4])
    emit('conflict',[[0]*20,[41]*20],6)
    rows = [v[1:] for v in load().values()]
    for size in (9,3,1):
        for ids in combinations(range(9),size):
            emit(''.join(map(str,ids)),[rows[i] for i in ids],16)
