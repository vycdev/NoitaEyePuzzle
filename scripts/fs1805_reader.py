"""Schedule the 840-letter puzzle reader using ranked banks and free-site fallback."""
from collections import Counter
from math import floor

from fs1805_run import OUT, WORK, from_pin
from ft1578_runtime import awake, pin, read, verify, write

RULE = OUT / 'READER_RULE.json'
TERMINAL = {'LEGAL_KEY', 'PROVED_KEYLESS'}


def rank_one_attempt(packet, supplied, ranked, selection, proposal, threshold):
    from fs1795_reader import separated

    observed = dict(zip(ranked['used'], ranked['banks'][0][0], strict=True))
    if not separated(list(observed.values()), packet['n']):
        return None
    if any(site not in selection['menus'][letter] for letter, site in observed.items()):
        return None
    forbidden = {(s + d) % packet['n'] for s in observed.values() for d in (-1, 0, 1)}
    menus = [[observed[x]] if x in observed else [s for s in menu if s not in forbidden]
             for x, menu in enumerate(selection['menus'])]
    if any(not menu for menu in menus):
        return None
    counts = Counter(x for row in supplied['crib'] for x in row)
    fixed = dict(packet['moves'])
    for x, row in enumerate(proposal['T']):
        if x not in fixed and counts[x] >= threshold:
            fixed[x] = row
    return packet | {'moves': sorted(fixed.items())}, {'menus': menus}


def proposal_from_archived(tag, packet, sites):
    from fs1805_run import OLD_WORK

    stem = f'fs1795-{tag}-r01'
    audit = OLD_WORK / 'workers' / f'{stem}.starts.json'
    if not audit.exists():
        return []
    expected = read(OLD_WORK / 'inputs' / f'{stem}.packet.json')
    if expected != packet | {'sites': sites}:
        return []
    rows = read(audit)
    for row in rows:
        verify(row['proposal'])
    return rows


def proposals(h, tag, packet, ranked, selection, rule, archive_tag, query):
    from fs1795_run import TerminalProbe
    from ji1728_run import choose
    from js1789_audit import fill
    from s83_1739_work import proposal_inputs

    trials = []
    order = read(h.adapter.FREEZE)['start_order']
    count = rule['early_starts']
    for rank, row in enumerate(ranked['banks'][:rule['root_trials']], 1):
        h.require_time()
        sites = fill(row[0], ranked['used'], packet['a'])
        if any(sites[int(x)] != site for x, site in selection['settled'].items()):
            continue
        stem = f'fs1805-{tag}-r{rank:02}'
        earlier = proposal_from_archived(archive_tag, packet, sites) if rank == 1 and archive_tag else []
        audit = WORK / 'workers' / f'{stem}.starts.json'
        archived = len(earlier)
        if archived:
            assert [row['index'] for row in earlier] == order[:archived]
            if not audit.exists():
                write(audit, earlier)

        def candidate(rows):
            best = choose(rows)
            return from_pin(best['proposal']) | {'sites': sites}, dict(
                rank=rank, starts=len(rows), selected=best['index'], hits=best['hits'],
                audit=pin(audit), bank=row[0], archived_starts=min(archived, len(rows)),
                cpu_seconds=sum(s['timing']['cpu_seconds'] for s in rows[archived:]),
                awake_seconds=sum(s['timing']['awake_seconds'] for s in rows[archived:]))

        def on_start(start):
            if start['index'] != order[count - 1]:
                return
            rows = (read(audit) or []) + [start]
            write(audit, rows)
            proposal, evidence = candidate(rows)
            result = query(proposal, evidence)
            if result is not None:
                raise TerminalProbe(result, evidence)

        if archived < len(order):
            paths = tuple(WORK / 'inputs' / f'{stem}.{kind}.json' for kind in ('packet', 'root'))
            write(paths[0], packet | {'sites': sites})
            timing = h.simple_worker(stem + '-root', 'root', rule['root_cpu_seconds'], *paths)
            trials.append(dict(rank=rank, timing=timing))
            if timing['status'] != 'FINISHED':
                continue
            root = read(paths[1])
            if not (root['root_complete'] and root['root_consistent']):
                continue
            pair = proposal_inputs(paths, WORK / 'inputs' / f'{stem}.prefix.packet.json')
        if archived >= count:
            proposal, evidence = candidate(earlier[:count])
            decision = query(proposal, evidence)
            if decision is not None:
                return proposal, evidence, trials, decision
        if archived < len(order):
            try:
                h.adapter.propose(stem, pair, on_start=on_start if archived < count else None)
            except TerminalProbe as done:
                return None, done.selected, trials, done.decision
        proposal, evidence = candidate(read(audit))
        return proposal, evidence, trials, None
    return None, None, trials, None


def solve(h, old, tag, packet, supplied, selection, ranked, *, archive_tag=None, matched=None):
    from jl1778_outer import reset_contradiction

    rule = read(RULE)
    started = awake()
    proof = reset_contradiction(supplied)
    if proof:
        return dict(status='PROVED_KEYLESS', reset_proof=proof, reader_cpu_seconds=0.,
                    starts=0, reader_phases=[], proposal_cpu_seconds=0., root_cpu_seconds=0.,
                    total_awake_seconds=awake() - started)
    phases = []
    rank_one_tried = False
    choice = None
    trials = []

    def reader(name, trial_packet, trial_selection, proposal, cap):
        h.require_time()
        allowance = floor(rule['reader_cpu_seconds'] - sum(x['reader_cpu_seconds'] for x in phases) - 4)
        budget = min(cap, allowance)
        if budget < 10:
            return None
        row = old.read_case(h, f'{tag}-{name}', trial_packet, trial_selection, proposal, budget)
        row['phase'] = name
        phases.append(row)
        if row['witness']:
            from fs1795_reader import certify
            certify(packet, from_pin(row['witness']))
        return row

    def rank_one(proposal, evidence):
        nonlocal rank_one_tried
        if (rank_one_tried or evidence is None or evidence['rank'] != 1
                or evidence['hits'] != sum(h.CUTS)):
            return None
        trial = rank_one_attempt(packet, supplied, ranked, selection, proposal, rule['rank_one_move_emissions'])
        if trial is None:
            return None
        rank_one_tried = True
        row = reader('rank-one', *trial, proposal, rule['rank_one_cpu_seconds'])
        return row if row and row['status'] == 'LEGAL_KEY' else None

    def early(proposal, evidence):
        if evidence['hits'] == sum(h.CUTS):
            return rank_one(proposal, evidence)
        if evidence['hits'] >= rule['early_minimum_hits']:
            row = reader('early-free', packet, selection, proposal, rule['early_free_cpu_seconds'])
            if row and row['status'] in TERMINAL:
                return row
        return None

    if matched is not None:
        # The matched suffix is never used to select a donor proposal.
        donor = from_pin(matched['source']) if matched.get('source') else {}
        proposal = donor.get('proposal')
        decision = None
    else:
        proposal, choice, trials, decision = proposals(h, tag, packet, ranked, selection, rule, archive_tag, early)
        if decision is None:
            decision = rank_one(proposal, choice)
    if decision is None:
        decision = reader('free', packet, selection, proposal, rule['reader_cpu_seconds'])
    assert decision is not None, 'Reader allocation exhausted without a decision'
    return dict(decision, reader_phases=phases, reader_cpu_seconds=sum(x['reader_cpu_seconds'] for x in phases),
                starts=choice['starts'] if choice else 0, proposal=choice,
                proposal_cpu_seconds=choice['cpu_seconds'] if choice else 0.,
                proposal_awake_seconds=choice['awake_seconds'] if choice else 0.,
                root_trials=trials, root_cpu_seconds=sum(r['timing']['cpu_seconds'] for r in trials),
                reused_proposal=matched.get('source') if matched else None,
                total_awake_seconds=awake() - started)


def proposal_site_probe(packet, menus, proposal, minimum_emissions):
    """Fix sites with one consistent coordinate under a near-complete prefix proposal."""
    from fs1795_reader import separated

    n = packet['n']
    support = [set() for _ in menus]
    counts = Counter()
    for crib, glyphs in zip(packet['crib'], packet['ciphertext'], strict=True):
        deck = proposal['q']
        for letter, glyph in zip(crib, glyphs, strict=True):
            if letter is None:
                break
            support[letter].add(deck.index(glyph))
            counts[letter] += 1
            deck = [deck[(site + 1) % n] for site in proposal['T'][letter]]
    pinned = {x: menu[0] for x, menu in enumerate(menus) if len(menu) == 1}
    for letter, sites in enumerate(support):
        if letter not in pinned and len(sites) == 1:
            site, = sites
            if site in menus[letter]:
                pinned[letter] = site
    if len(pinned) == sum(len(menu) == 1 for menu in menus) or not separated(list(pinned.values()), n):
        return None
    forbidden = {(s + d) % n for s in pinned.values() for d in (-1, 0, 1)}
    refined = [[pinned[x]] if x in pinned else [s for s in menu if s not in forbidden]
               for x, menu in enumerate(menus)]
    if any(not menu for menu in refined):
        return None
    fixed = dict(packet['moves'])
    for letter, count in counts.items():
        if count >= minimum_emissions and len(support[letter]) == 1:
            fixed.setdefault(letter, proposal['T'][letter])
    return packet | {'moves': sorted(fixed.items())}, refined
