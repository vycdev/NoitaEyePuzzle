from tree import TMP, OUT, load, save, score, digest, perf_counter, w

if __name__ == '__main__':
    start = perf_counter()
    packets = load(TMP/'packets.json')
    decisions = [score(packet, packet['menu']) for packet in packets]
    path = TMP/'lists.json'
    save(path, decisions)
    save(OUT/'seal.json', dict(utc=w.utc(), lists=digest(path),
         packets=digest(TMP/'packets.json'), seconds=perf_counter()-start))
    print(load(OUT/'seal.json'))
