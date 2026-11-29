#!/usr/bin/env python3
"""Parse raw go cover profile for per-package statement coverage."""
import re
from collections import defaultdict

with open('/tmp/cover_cron.out') as f:
    lines = f.readlines()

# Skip the mode line
mode = lines[0].strip() if lines else "unknown"
lines = lines[1:]

pkg_stmts = defaultdict(lambda: {'total': 0, 'covered': 0})

for line in lines:
    line = line.strip()
    if not line:
        continue
    # Format: file.go:start_line.start_col,end_line.end_col num_stmts count
    parts = line.split(':')
    if len(parts) < 2:
        continue
    filepath = parts[0]
    rest = ':'.join(parts[1:])
    # rest = start_line.start_col,end_line.end_col num_stmts count
    m = re.match(r'(\d+\.\d+),(\d+\.\d+)\s+(\d+)\s+(\d+)', rest)
    if not m:
        continue
    num_stmts = int(m.group(3))
    count = int(m.group(4))

    # Extract package from filepath
    pkg = filepath.replace('github.com/AdguardTeam/AdGuardHome/', '')
    pkg = re.sub(r'/[^/]+$', '', pkg)

    pkg_stmts[pkg]['total'] += num_stmts
    if count > 0:
        pkg_stmts[pkg]['covered'] += num_stmts

results = []
for pkg, stats in pkg_stmts.items():
    pct = (stats['covered'] / stats['total'] * 100) if stats['total'] > 0 else 0
    results.append((pkg, pct, stats['covered'], stats['total']))

results.sort(key=lambda x: -x[1])

total_covered = sum(s['covered'] for s in pkg_stmts.values())
total_stmts = sum(s['total'] for s in pkg_stmts.values())
total_pct = (total_covered / total_stmts * 100) if total_stmts > 0 else 0

print(f"=== Per-Package Statement Coverage (mode: {mode}) ===")
print(f"{'Package':<45} {'Coverage':>8} {'Covered':>8} {'Total':>8}")
print("=" * 75)
for pkg, pct, covered, total in results:
    print(f"{pkg:<45} {pct:>7.1f}% {covered:>8} {total:>8}")
print("=" * 75)
print(f"{'TOTAL':<45} {total_pct:>7.1f}% {total_covered:>8} {total_stmts:>8}")
