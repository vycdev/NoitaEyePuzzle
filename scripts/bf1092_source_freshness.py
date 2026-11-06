"""Check selected public IDs and source hashes against the sealed safe audit."""
from bf1092_common import *
def main():
    reservation=read(R/'RESERVATIONS1092.json');inv=read(ROOT/reservation['audit']['inventory']['path']);known=set(inv['hashes']);rows=[]
    for book in read(R/'SOURCES1092.json')['books']:
        rows.append(dict(book=book['book'],raw_hash_previously_observed=book['raw']['sha256'] in known,normalized_hash_previously_observed=book['normalized']['sha256'] in known,id_previously_observed=book['book'] in inv['ids']))
    assert not any(any(v for k,v in row.items() if k!='book') for row in rows)
    result=dict(passed=True,rows=rows,scope='No selected ID/raw/normalized hash appears in the accessible pre-generation metadata audit; protected and unpublished reservations remain outside scope.')
    target=R/'SOURCE_FRESHNESS1092.json'
    if target.exists():assert read(target)==result
    else:write(target,result)
if __name__=='__main__':main()
