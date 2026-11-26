"""Audit new public Gutenberg books against the committed research record."""
from hashlib import sha256
import re
from collections import defaultdict
from urllib.request import Request, urlopen

from fs1817_run import OUT, WORK, checkpoint
from fs1817_stages import git
from ft1578_runtime import ROOT, pin, read


def searchable_paths():
    # Source registration files, the folded ledger, and source declarations in code.
    # Search through tracked metadata only. Bulk corpus and evaluator paths are excluded.
    manifests = ('BOOK', 'BIBLIO', 'CORPUS', 'CORPORA', 'FREEZE', 'SOURCE', 'ROSTER',
                 'MANIFEST', 'PROTOCOL', 'PUBLIC_SOURCE', 'REPRODUCE')
    patterns = ['notes/IDEAS.md', 'README.md', 'data/reference_texts/README.md',
                ':(glob)notes/pending/step*_IDEAS_ROWS.md', ':(glob)notes/*SOURCE*.md',
                ':(glob)notes/*CORPUS*.md', ':(glob)notes/*CORPORA*.md',
                ':(glob)scripts/*source*.py', ':(glob)scripts/*data*.py',
                ':(glob)scripts/*corpus*.py', ':(glob)scripts/*book*.py',
                ':(glob)scripts/*prepare*.py', ':(glob)scripts/*run*.py']
    patterns += [f':(glob,icase)results/*/*{name}*.{ext}'
                 for name in manifests for ext in ('json', 'md')]
    return sorted({path for path in git('ls-files', '--', *patterns).stdout.splitlines()
                   if not path.startswith(str(OUT.relative_to(ROOT)) + '/')
                   and not any(part in {'raw', 'truth', 'generated', 'evaluator'} for part in path.split('/'))})


def source_index(h, paths, candidates):
    """Index the checked-out bytes of the pinned source metadata once."""
    books = {row[0]: row[1].casefold() for menu in candidates.values() for row in menu}
    prefix = r"""(?:pg[:_ -]?|ebooks/|epub/|book[-_ #:]+|["']id["']\s*:\s*)"""
    identifiers = {n: re.compile(rf'{prefix}{n}(?![0-9])') for n in books}
    hashes = defaultdict(list)
    seen = defaultdict(list)
    digest_pattern = re.compile(r'\b[0-9a-f]{64}\b')
    for offset in range(0, len(paths), 220):
        h.require_time()
        batch = paths[offset:offset + 220]
        git('diff', '--quiet', 'HEAD', '--', *batch)
        for path in batch:
            data = (ROOT / path).read_text(encoding='utf-8', errors='replace').casefold()
            for number, title in books.items():
                if title in data or (str(number) in data and identifiers[number].search(data)):
                    seen[number].append(path)
            for digest in set(digest_pattern.findall(data)):
                hashes[digest].append(path)
    return seen, hashes


def public_book(h, number, title, author, language):
    from nj1775_run import mirror, parse_body

    pattern = re.compile(re.escape(title), re.I)
    canonical = f'https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt'
    urls = (canonical, f'https://www.gutenberg.org/files/{number}/{number}-0.txt',
            mirror(number), mirror(number).replace('-0.txt', '-8.txt'))
    errors = []
    for url in urls:
        h.require_time()
        try:
            request = Request(url, headers={'User-Agent': 'Synthetic puzzle practice study'})
            with urlopen(request, timeout=15) as stream:
                wire = stream.read(4_000_001)
            assert 25_000 <= len(wire) <= 4_000_000
            encoding = 'iso-8859-1' if url.endswith('-8.txt') else 'utf-8-sig'
            raw = wire.decode(encoding)
            _, body = parse_body(raw)
            front = raw[:7000]
            assert len(body) >= 25000 and pattern.search(front) and author.split()[-1].casefold() in front.casefold()
            label = re.search(r'^Language:\s*(\w+)', front, re.I | re.M)
            assert (label and label[1].casefold() == language.casefold()) or (
                not label and re.search(rf'START OF THE PROJECT GUTENBERG EBOOK {number}\b', front, re.I))
        except (OSError, ValueError, AssertionError) as error:
            errors.append(f'{url} {error!r}')
            continue
        path = WORK / 'sources' / f'pg{number}.txt'
        path.write_text(raw, encoding='utf-8')
        return dict(id=number, title=title, author=author, language=language[:2].lower(),
                    catalog=f'https://www.gutenberg.org/ebooks/{number}', fetch_url=url,
                    raw=pin(path), wire_sha256=sha256(wire).hexdigest(), wire_encoding=encoding,
                    normalized_sha256=sha256(body.encode()).hexdigest(), normalized_chars=len(body))
    raise OSError(' | '.join(errors))


def audited_books(h):
    h.require_time()
    candidates = read(OUT / 'SOURCE_CANDIDATES.json')
    git('pull', '--rebase', 'origin', 'main')
    revision = git('rev-parse', 'HEAD').stdout.strip()
    scope = searchable_paths()
    assert 'notes/IDEAS.md' in scope and len(scope) > 100
    ref_names = git('ls-files', '--', 'data/reference_texts/pg*.txt',
                    'data/reference_texts/*_pg*.txt').stdout.splitlines()
    scope_digest = sha256('\n'.join(scope).encode()).hexdigest()
    prior_books, prior_hashes = source_index(h, scope, candidates)
    books, rejected = {}, {}
    for tag, menu in candidates.items():
        for number, title, author, language in menu:
            h.require_time()
            if number in rejected or number in {book['id'] for book in books.values()}:
                continue
            seen = list(prior_books[number])
            seen += [path for path in ref_names if re.search(rf'pg{number}([^0-9]|$)', path, re.I)]
            if seen:
                rejected[str(number)] = dict(reason='prior title or Gutenberg ID', paths=seen[:30], total=len(seen))
                continue
            try:
                book = public_book(h, number, title, author, language)
            except OSError as error:
                rejected[str(number)] = dict(reason='public source unavailable or differing metadata', detail=str(error))
                continue
            for digest in {book['raw']['sha256'], book['wire_sha256'], book['normalized_sha256']}:
                seen.extend(prior_hashes[digest])
            known = {book['normalized_sha256'] for book in books.values()}
            if seen or book['normalized_sha256'] in known:
                rejected[str(number)] = dict(reason='matching source hash', paths=seen[:30], total=len(seen))
                continue
            books[tag] = book
            checkpoint('BOOKS_PROGRESS', status='RUNNING', books=books, rejected=rejected)
            break
        else:
            checkpoint('BOOKS_PROGRESS', status='CANDIDATES_EXHAUSTED', case=tag, books=books, rejected=rejected)
            raise OSError(f'No new audited public source available for {tag}')
    checkpoint('BOOKS', status='AUDITED_BEFORE_DRAW', books=books, rejected=rejected,
               commit=revision, reviewed_tracked_metadata_paths=len(scope), path_list_sha256=scope_digest,
               scope='Folded ledger and pending Tier 1 rows, tracked public book/corpus/source and freeze '
                     'manifests, source declaration scripts, and names of tracked reference texts. Compared '
                     'catalog IDs, titles, raw and normalized hashes against the recorded source history.')
    return books
