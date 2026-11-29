#!/usr/bin/env python3
"""Fetch full GitHub release notes for security-relevant AdGuardHome releases
and try to scrape the AdGuard blog for DNS/DoH posts."""
import urllib.request, json, re, sys

# ── 1. Full GitHub release notes ─────────────────────────────────────────
print("=" * 70)
print("FULL GITHUB RELEASE NOTES (security-relevant)")
print("=" * 70)
gh_url = "https://api.github.com/repos/AdguardTeam/AdGuardHome/releases?per_page=10"
try:
    req = urllib.request.Request(gh_url, headers={'User-Agent': 'research-script/1.0'})
    with urllib.request.urlopen(req, timeout=30) as resp:
        releases = json.loads(resp.read())
    for r in releases:
        body = r.get('body', '') or ''
        # Check if this release has DNS/DoH/DoQ/security content
        keywords = ['DoH', 'DoQ', 'DNS-over', 'JIGGLE', 'resource exhaustion', 'Security', 'CVE', 'GHSA']
        if any(k in body for k in keywords):
            print(f"\n{'─' * 70}")
            print(f"Release: {r['name']}  |  Tag: {r['tag_name']}")
            print(f"Published: {r['published_at'][:10]}")
            print(f"URL: {r['html_url']}")
            print(f"Body:\n{body}")
            print()
except Exception as e:
    print(f"GitHub error: {e}")

# ── 2. AdGuard blog via curl ──────────────────────────────────────────────
print("\n" + "=" * 70)
print("ADGUARD BLOG")
print("=" * 70)
blog_urls = [
    "https://adguard.com/en/blog/",
    "https://adguard.com/blog/",
]
for url in blog_urls:
    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
        })
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode('utf-8', errors='replace')
        print(f"\nFetched: {url} ({len(html)} bytes)")
        # Extract blog post links
        links = re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', html, re.DOTALL)
        blog_posts = []
        for href, text in links:
            clean = re.sub(r'<[^>]+>', '', text).strip()
            if href and clean and ('blog' in href.lower() or 'post' in href.lower()):
                if not href.startswith('http'):
                    href = urllib.parse.urljoin(url, href)
                blog_posts.append((clean, href))
        print(f"Found {len(blog_posts)} blog-related links:")
        for clean, href in blog_posts[:30]:
            print(f"  {clean[:80]} -> {href}")
        # Extract page titles/headers
        titles = re.findall(r'<h[1-3][^>]*>(.*?)</h[1-3]>', html, re.DOTALL)
        print(f"\nHeaders found ({len(titles)}):")
        for t in titles[:20]:
            clean = re.sub(r'<[^>]+>', '', t).strip()
            if clean:
                print(f"  {clean[:100]}")
        break
    except Exception as e:
        print(f"  {url} -> Error: {e}")
