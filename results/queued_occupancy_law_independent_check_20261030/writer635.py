"""The actual machine/Markdown result writer, also exercised by fixtures."""
import json
from pathlib import Path


def classify(e):
    if not e['controls_pass']:
        return 'FAILED_CONTROL'
    if e.get('budget_stop') or e['covered_cells'] != e['expected_cells']:
        return 'INCOMPLETE'
    if e['discrepancies']:
        return 'COUNTEREXAMPLE' if e.get('independent_replay') else 'INCOMPLETE'
    return 'AGREES_FINITE'


def write_result(folder, evidence):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    result = dict(evidence, verdict=classify(evidence))
    (folder / 'SUMMARY.json').write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
    text = '# Queued occupancy independent check\n\n'
    text += f"Verdict: **{result['verdict']}**.\n\n"
    text += f"Exact rational comparison cells: {result['covered_cells']}/{result['expected_cells']}. "
    text += f"Discrepancies: {result['discrepancies']}. Controls: {result['controls_pass']}.\n\n"
    text += f"Budget stop: {result.get('budget_stop', False)}. "
    text += f"Independent replay: {result.get('independent_replay', False)}.\n"
    (folder / 'SUMMARY.md').write_text(text)
    return result
