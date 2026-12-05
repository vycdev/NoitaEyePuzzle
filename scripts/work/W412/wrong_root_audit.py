"""Prove wrong-root contradictions from the raw sealed prefixes."""
from collections import defaultdict

from cohort import RESULTS, WORK
from ft1578_runtime import pin, read, write
from run import utc

N = 83
SPACE = 26


def prove(packet):
    observations = []
    by_card = defaultdict(list)
    prefix_tokens = {}
    for body, (wire, crib) in enumerate(zip(packet['glyphs'], packet['crib'], strict=True), 1):
        anchor, offset = (), 0
        for cell, (glyph, token) in enumerate(zip(wire[:30], crib, strict=True), 1):
            prefix = tuple(wire[:cell])
            point = [body,cell,glyph,token,offset]
            earlier = prefix_tokens.setdefault(prefix, point)
            if earlier[3] != token:
                return dict(kind='Conflicting reads at one wire prefix', observations=[earlier,point])
            index = len(observations)
            observations.append((anchor, point))
            by_card[anchor,glyph].append(index)
            if token == SPACE:
                anchor, offset = prefix, 0
            else:
                offset += 1
    links = defaultdict(list)
    for indices in by_card.values():
        pivot = indices[0]
        _, _, _, source, left = observations[pivot][1]
        for target in indices[1:]:
            _, _, _, dest, right = observations[target][1]
            links[source].append((dest, left-right, pivot, target))
            links[dest].append((source, right-left, target, pivot))
    positions = {}
    for token in sorted({p[3] for _,p in observations}):
        if token in positions:
            continue
        coords = {token:0}
        paths = {token:[]}
        stack = [token]
        while stack:
            source = stack.pop()
            for dest, distance, a, b in links[source]:
                location = (coords[source]+distance) % N
                proof = [*paths[source], [observations[a][1], observations[b][1]]]
                if dest not in coords:
                    coords[dest] = location
                    paths[dest] = proof
                    stack.append(dest)
                elif location != coords[dest]:
                    return dict(kind='Nonzero reader-offset cycle', paths=[proof, paths[dest]],
                                residues=[location,coords[dest]])
        seen = {}
        for reader, position in sorted(coords.items()):
            other = seen.setdefault(position, reader)
            if other != reader:
                return dict(kind='Distinct readers forced to coincide', paths=[paths[other],paths[reader]],
                            readers=[other,reader], residue=position)
            positions[reader] = token, position, paths[reader]
    seen = {}
    for anchor, point in observations:
        _, _, glyph, token, offset = point
        component, position, path = positions[token]
        residue = (position+offset)%N
        earlier, earlier_path = seen.setdefault((anchor,component,residue), (point,path))
        if earlier[2] != glyph:
            return dict(kind='Two glyphs forced to one board slot', observations=[earlier,point],
                        anchor=anchor, paths=[earlier_path,path], residue=residue)
    return dict(kind='UNKNOWN')


def main():
    grades = read(RESULTS/'grades.json')['grades']
    proofs = {row['group']:prove(read(WORK/'tickets'/ticket/'packet.json'))
              for ticket,row in grades.items() if row['arm'] == 'wrong'}
    write(RESULTS/'wrong_root.json', dict(utc=utc(), rule=pin(RESULTS/'wrong_root_protocol.md'), proofs=proofs))


if __name__ == '__main__':
    main()
