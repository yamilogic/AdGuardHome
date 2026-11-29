#!/usr/bin/env python3
"""Count LOC across all source files in the repo using pygount-style analysis."""
import os
import subprocess
import re
from collections import defaultdict

import utils.transport
import utils.session
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Language mapping by extension
LANG_MAP = {
    '.go': 'Go',
    '.ts': 'TypeScript',
    '.js': 'JavaScript',
    '.tsx': 'TypeScript',
    '.jsx': 'JavaScript',
    '.json': 'JSON',
    '.yaml': 'YAML',
    '.yml': 'YAML',
    '.mod': 'Go Module',
    '.sum': 'Go Checksum',
    '.sh': 'Shell',
    '.md': 'Markdown',
    '.css': 'CSS',
    '.html': 'HTML',
    '.proto': 'Protocol Buffers',
    '.conf': 'Configuration',
    '.txt': 'Text',
}

# Directories to skip
SKIP_DIRS = {'.git', 'node_modules', 'vendor', 'third_party', 'dist', 'build',
             'bamboo-specs', '.cache', '__pycache__', '.next', '.turbo'}

results = defaultdict(lambda: {'files': 0, 'code': 0, 'comment': 0, 'blank': 0, 'total': 0})

def count_file(path):
    """Count lines in a file, categorizing code/comment/blank."""
    ext = os.path.splitext(path)[1]
    lang = LANG_MAP.get(ext, os.path.splitext(path)[1] or 'unknown')
    code = 0
    comment = 0
    blank = 0
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            lines = f.readlines()
        in_block_comment = False
        for line in lines:
            stripped = line.strip()
            if in_block_comment:
                comment += 1
                if '*/' in stripped:
                    in_block_comment = False
                continue
            # Go-style comments
            if stripped.startswith('/*'):
                in_block_comment = True
                comment += 1
                if '*/' in stripped:
                    in_block_comment = False
                continue
            if stripped.startswith('//') or stripped.startswith('*/'):
                comment += 1
                continue
            # YAML/Shell-style line comments
            if ext in ('.yaml', '.yml', '.sh', '.conf') and stripped.startswith('#'):
                comment += 1
                continue
            # JS/TS block comments
            if stripped.startswith('/*') and ext in ('.js', '.ts', '.tsx', '.jsx', '.css'):
                in_block_comment = True
                comment += 1
                if '*/' in stripped:
                    in_block_comment = False
                continue
            if stripped.startswith('//') and ext in ('.js', '.ts', '.tsx', '.jsx'):
                comment += 1
                continue
            if not stripped:
                blank += 1
                continue
            code += 1
        total = code + comment + blank
        results[lang]['files'] += 1
        results[lang]['code'] += code
        results[lang]['comment'] += comment
        results[lang]['blank'] += blank
        results[lang]['total'] += total
    except (IOError, OSError):
        pass

def walk_dir(d):
    for root, dirs, files in os.walk(d):
        # Skip excluded dirs
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith('.')]
        for f in files:
            ext = os.path.splitext(f)[1]
            if ext in LANG_MAP or ext in ('.go', '.mod'):
                count_file(os.path.join(root, f))

walk_dir(REPO)

# Print summary
total_code = 0
total_comment = 0
total_blank = 0
total_files = 0

print("=" * 80)
print(f"{'Language':<20} {'Files':>8} {'Code':>10} {'Comment':>10} {'Blank':>10} {'Total':>10} {'%':>6}")
print("=" * 80)
for lang in sorted(results.keys(), key=lambda k: results[k]['code'], reverse=True):
    r = results[lang]
    total_code += r['code']
    total_comment += r['comment']
    total_blank += r['blank']
    total_files += r['files']
    pct = (r['code'] / total_code * 100) if total_code > 0 else 0
    print(f"{lang:<20} {r['files']:>8} {r['code']:>10} {r['comment']:>10} {r['blank']:>10} {r['total']:>10} {pct:>5.1f}%")

print("=" * 80)
print(f"{'TOTAL':<20} {total_files:>8} {total_code:>10} {total_comment:>10} {total_blank:>10} {total_code+total_comment+total_blank:>10}")
print(f"\nTotal LOC (code): {total_code}")
print(f"Total files: {total_files}")
comment_ratio = (total_comment / (total_code + total_comment) * 100) if (total_code + total_comment) > 0 else 0
print(f"Comment ratio: {comment_ratio:.1f}%")
