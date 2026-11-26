"""Sample fresh puzzle practice spans with the inherited public-text checks."""

from pathlib import Path
import re
from unittest.mock import patch

import fd1848_sources as prior
from fd1847_setup import PACKET_PIN, Practice, digest, git, pin, read, source_inputs
from fd1850_setup import BASE, PARENT, check, seed


TOKENS = re.compile(rb'(?<![a-zA-Z0-9])(?:[0-9]{10,78}|[a-fA-F0-9]{64})(?![a-zA-Z0-9])')
HEX64 = re.compile(rb'[a-f0-9]{64}')
EXCLUDED = re.compile(r'w4search_1846|ws1846_|retrefute_1849|rr1849_', re.I)


def public_metadata(_specs):
    """Reuse the exact public metadata allowlist retained by step 1848."""
    archived = read(PARENT / 'DEVELOPMENT.json')['source_audit']['metadata']
    paths = archived['paths']
    assert digest(paths) == archived['paths_sha256']
    tokens = set()
    for path in paths:
        check()
        assert not (prior.FORBIDDEN.search(path) or EXCLUDED.search(path)), path
        assert prior.META.fullmatch(Path(path).name), path
        tokens.update(token.lower() for token in TOKENS.findall(git('show', f'{BASE}:{path}')))
    assert len(tokens) == archived['literal_candidate_seed_tokens']
    return tokens, dict(archived, checked_at=BASE, path_count=len(paths))


class SourcePanel(prior.SourcePanel):
    def __init__(self, geometry):
        specs, bodies = source_inputs()
        parent = read(PARENT / 'DEVELOPMENT.json')
        for path in PACKET_PIN.values():
            rows = read(path)['scores']
            assert pin(rows['path']) == rows
        with patch.object(prior, 'audit_metadata', public_metadata):
            super().__init__(specs, bodies, Practice(geometry['frame'], bodies), parent['new_sources'])
        historical = self.audited['blocked_fragment_hashes']
        assert historical == parent['source_audit']['blocked_fragment_hashes'] + 60 * 14
        literal_hashes = {token.decode() for token in self.literal_tokens if HEX64.fullmatch(token)}
        self.hashes.update(literal_hashes)
        self.audited['history']['receipt_rows']['1848/new_free'] = len(parent['new_sources'])
        self.audited['literal_metadata_hash_tokens_checked'] = len(literal_hashes)
        self.audited['combined_initial_hash_pool_sha256'] = digest(sorted(self.hashes))

    def draw(self, cohort, lang, index):
        with patch.object(prior, 'seed', seed), patch.object(prior, 'check', check):
            return super().draw(cohort, lang, index)
