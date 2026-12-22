import csv
from pathlib import Path


def measure(rows, field, k):
    ids = [r['id'] for r in rows]
    ranks = [int(r[field]) for r in rows if r[field]]
    if len(set(ids)) != len(ids) or not all(ids):
        raise ValueError('重复或空编号')
    if sorted(ranks) != list(range(1, len(ranks)+1)) or not 1 <= k <= len(ranks):
        raise ValueError('排名重复、缺失或容量无效')
    if any(r['target'] not in ('0', '1') for r in rows):
        raise ValueError('标注异常')
    targets = sum(int(r['target']) for r in rows)
    if not targets:
        raise ValueError('无目标样本')
    hit = sum(int(r['target']) for r in rows if r[field] and int(r[field]) <= k)
    return hit, k-hit, targets-hit, round(hit/k*100, 1), round(hit/targets*100, 1)


def data():
    with Path(__file__).with_name('sample.csv').open(encoding='utf8') as f:
        return list(csv.DictReader(f))


if __name__ == '__main__':
    for name, k in [('A', 30), ('A', 15), ('B', 15)]:
        print(name, k, *measure(data(), name, k))
