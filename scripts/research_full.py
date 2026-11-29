#!/usr/bin/env python3
"""Get full abstracts for key arXiv papers and try AdGuard DNS blog with
redirect handling."""
import urllib.request, urllib.parse, urllib.error, json, re, sys

def fetch_url(url, timeout=15):
    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        # Build opener that follows redirects and handles cookies
        opener = urllib.request.build_opener(urllib.request.HTTPRedirectHandler)
        resp = opener.open(req, timeout=timeout)
        return resp.read().decode('utf-8', errors='replace')
    except Exception as e:
        return f"ERROR: {e}"

def strip_tags(text):
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'&amp;', '&', text)
    text = re.sub(r'&lt;', '<', text)
    text = re.sub(r'&gt;', '>', text)
    text = re.sub(r'&quot;', '"', text)
    text = re.sub(r'&#39;', "'", text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

# ── 1. Full abstracts for top arXiv papers ──────────────────────────────
import xml.etree.ElementTree as ET
ns = {'a': 'http://www.w3.org/2005/Atom'}
paper_ids = ['2606.10097', '2509.24174', '2305.00790', '2208.04991', '2202.02987', '1906.09682']

print("=" * 70)
print("FULL DETAILS FOR TOP DNS PRIVACY PAPERS")
print("=" * 70)
for pid in paper_ids:
    url = f"https://export.arxiv.org/api/query?id_list={pid}"
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            data = resp.read()
        root = ET.fromstring(data)
        entry = root.find('a:entry', ns)
        if entry:
            title = entry.find('a:title', ns).text.strip().replace('\n', ' ')
            published = entry.find('a:published', ns).text[:10]
            authors = ', '.join(a.find('a:name', ns).text for a in entry.findall('a:author', ns))
            summary = entry.find('a:summary', ns).text.strip()
            cats = ', '.join(c.get('term') for c in entry.findall('a:category', ns))
            # Get updated date
            updated = entry.find('a:updated', ns)
            updated_str = updated.text[:10] if updated is not None else published
            print(f"\n[{pid}] {title}")
            print(f"  Authors: {authors}")
            print(f"  Published: {published} | Updated: {updated_str}")
            print(f"  Categories: {cats}")
            print(f"  Full Abstract ({len(summary)} chars):")
            print(f"  {summary}")
            print()
    except Exception as e:
        print(f"  [{pid}] Error: {e}")

# ── 2. AdGuard DNS blog with redirect handling ──────────────────────────
print("\n" + "=" * 70)
print("ADGUARD DNS BLOG (adguard-dns.io)")
print("=" * 70)
for url in ["https://adguard-dns.io/en/blog/", "https://adguard-dns.io/en/blog", "https://adguard-dns.io/blog/"]:
    html = fetch_url(url)
    if not html.startswith("ERROR"):
        print(f"\nFetched: {url} ({len(html)} bytes)")
        # Extract all links
        links = re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', html, re.DOTALL)
        blog_links = []
        for href, text in links:
            clean = strip_tags(text)
            if href and clean and ('blog' in href.lower() or 'dns' in clean.lower() or 'privacy' in clean.lower()):
                if not href.startswith('http'):
                    href = urllib.parse.urljoin(url, href)
                blog_links.append((clean, href))
        if blog_links:
            print(f"Found {len(blog_links)} relevant links:")
            for clean, href in blog_links[:20]:
                print(f"  {clean[:80]} -> {href}")
        else:
            print("No relevant blog links found.")
            # Show some text content
            text = strip_tags(html)[:500]
            print(f"Page text preview: {text}")
        break
    else:
        print(f"  {url} -> {html}")

# ── 3. Try GitHub GHSA advisory pages ───────────────────────────────────
print("\n" + "=" * 70)
print("GITHUB SECURITY ADVISORIES")
print("=" * 70)
ghsas = ['GHSA-p5f5-3p5g-rfjw', 'GHSA-4qjf-2hgm-92q6', 'GHSA-w6v6-f44j-3rj2', 'GHSA-xgx4-4h9w-53pv']
for ghsa in ghsas:
    url = f"https://github.com/advisories/{ghsa}"
    html = fetch_url(url)
    if not html.startswith("ERROR"):
        print(f"\n{ghsa} ({url})")
        # Extract key info
        title_match = re.search(r'<title>(.*?)</title>', html, re.DOTALL)
        if title_match:
            print(f"  Title: {strip_tags(title_match.group(1))}")
        # Look for vulnerability body
        body_match = re.search(r'<div[^>]*class="markdown-body[^"]*"[^>]*>(.*?)</div>', html, re.DOTALL)
        if body_match:
            text = strip_tags(body_match.group(1))[:500]
            print(f"  Body preview: {text}")
        else:
            # Try to find description
            desc_match = re.search(r'<p[^>]*>(.*?)</p>', html, re.DOTALL)
            if desc_match:
                text = strip_tags(desc_match.group(1))[:500]
                print(f"  Description: {text}")
    else:
        print(f"  {ghsa} -> {html}")
