"""Offline V7 economic prioritization. Keep input/output private. No publication.
Inputs are manually verified estimates and confirmed ledger amounts, in EUR.
A score is a planning heuristic, not a forecast or platform metric.
"""
import argparse
import json
import math
from pathlib import Path


def number(v, name, minimum=0, maximum=None):
    if v is None:
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < minimum or (maximum is not None and v > maximum):
        raise ValueError(f'Invalid {name}')
    return v


def evaluate(row):
    revenue = number(row.get('expected_income_eur'), 'expected_income_eur')
    cost = number(row.get('expected_cost_eur'), 'expected_cost_eur')
    hours = number(row.get('expected_hours'), 'expected_hours')
    confidence = number(row.get('confidence'), 'confidence', 0, 1)
    risk = number(row.get('risk'), 'risk', 0, 1)
    received = number(row.get('confirmed_income_eur'), 'confirmed_income_eur')
    spent = number(row.get('confirmed_cost_eur'), 'confirmed_cost_eur')
    actual_hours = number(row.get('actual_hours'), 'actual_hours')
    views = number(row.get('verified_views'), 'verified_views')
    # Never infer zero from absent data. Expected income is separate from receipts.
    profit = received - spent if received is not None and spent is not None else None
    score = None
    if all(v is not None for v in (revenue, cost, hours, confidence, risk)) and hours > 0:
        net_per_hour = (revenue - cost) / hours
        # Uncertainty must not make loss-making ideas more attractive.
        score = net_per_hour * confidence * (1-risk) if net_per_hour >= 0 else net_per_hour
    required = ('rights_verified', 'facts_verified', 'qa_verified', 'final_mp4_verified',
                'destination_verified', 'permissions_verified', 'quota_verified',
                'approval_verified', 'deduplication_verified', 'disclosures_verified')
    missing = [k for k in required if row.get(k) is not True]
    return {'id': row['id'], 'priority_score': score,
            'planning_status': 'exploration' if score is None else 'scored_estimate',
            'confirmed_profit_eur': profit,
            'roi': profit/spent if profit is not None and spent else None,
            'confirmed_profit_per_hour': profit/actual_hours if profit is not None and actual_hours else None,
            'confirmed_profit_per_1000_views': 1000*profit/views if profit is not None and views else None,
            'publication_preflight': 'blocked' if missing else 'checks_recorded_not_published',
            'missing_checks': missing}


def rank(rows):
    if not isinstance(rows, list):
        raise ValueError('Expected list')
    ids = set()
    results = []
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get('id'), str) or not row['id'].strip() or row['id'] in ids:
            raise ValueError('Invalid or duplicate episode id')
        ids.add(row['id'])
        results.append(evaluate(row))
    def key(r):
        s = r['priority_score']
        return (1, 0) if s is None else ((0, -s) if s >= 0 else (2, -s))
    return sorted(results, key=key)


def self_test():
    assert evaluate({'id':'a'})['confirmed_profit_eur'] is None
    assert evaluate({'id':'a', 'confirmed_income_eur':0, 'confirmed_cost_eur':0})['confirmed_profit_eur'] == 0
    assert evaluate({'id':'a', 'confirmed_income_eur':8, 'confirmed_cost_eur':2, 'actual_hours':3, 'verified_views':3000})['confirmed_profit_per_hour'] == 2
    base = dict(expected_income_eur=20, expected_cost_eur=4, expected_hours=2, confidence=.5, risk=.25)
    assert evaluate(dict(base,id='a'))['priority_score'] == 3
    assert [r['id'] for r in rank([{'id':'unknown'},dict(base,id='positive'),dict(base,id='loss',expected_income_eur=0)])] == ['positive','unknown','loss']
    assert evaluate({'id':'a'})['publication_preflight'] == 'blocked'
    assert evaluate({'id':'a', 'rights_verified':True})['publication_preflight'] == 'blocked'
    try:
        rank([{'id':'a'},{'id':'a'}])
    except ValueError:
        pass
    else:
        raise AssertionError('duplicate accepted')
    print('V7 synthetic self-tests passed; no production or publication tested')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        self_test()
    elif args.input and args.output:
        if args.input.resolve() == args.output.resolve():
            parser.error('Input and output must differ')
        result = rank(json.loads(args.input.read_text(encoding='utf-8')))
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    else:
        parser.error('Provide --input and --output or --self-test')
