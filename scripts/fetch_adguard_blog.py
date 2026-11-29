#!/usr/bin/env python3
"""Fetch AdGuard blog RSS and AdGuard DNS blog for DNS privacy/DoH content."""
import urllib.request, urllib.parse, json, re

def fetch_url(url, timeout=15):
    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
        })
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode('utf-8', errors='replace')
    except Exception as e:
        return f"ERROR: {e}"

def strip_tags(text):
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

# ── 1. AdGuard blog RSS ─────────────────────────────────────────────────
print("=" * 70)
print("ADGUARD BLOG RSS FEED")
print("=" * 70)
rss = fetch_url("https://adguard.com/blog/rss-en.xml")
print(f"RSS feed fetched ({len(rss)} bytes)\n")
items = re.findall(r'<item>(.*?)</item>', rss, re.DOTALL)
print(f"Found {len(items)} items\n")
for i, item in enumerate(items[:15]):
    title = re.search(r'<title>(.*?)</title>', item, re.DOTALL)
    link = re.search(r'<link>(.*?)</link>', item, re.DOTALL)
    desc = re.search(r'<description>(.*?)</description>', item, re.DOTALL)
    pub = re.search(r'<pubDate>(.*?)</pubDate>', item, re.DOTALL)
    t = strip_tags(title.group(1)) if title else '?'
    l = link.group(1).strip() if link else '?'
    d = strip_tags(desc.group(1))[:300] if desc else '?'
    p = pub.group(1).strip() if pub else '?'
    print(f"{i+1}. {t}")
    print(f"   URL: {l}")
    print(f"   Date: {p}")
    print(f"   Desc: {d}")
    print()

# ── 2. AdGuard DNS blog ─────────────────────────────────────────────────
print("=" * 70)
print("ADGUARD DNS BLOG")
print("=" * 70)
dns_blog_html = fetch_url("https://adguard-dns.io/en/blog/")
print(f"Fetched ({len(dns_blog_html)} bytes)\n")
# Extract blog post links
links = re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', dns_blog_html, re.DOTALL)
blog_links = []
for href, text in links:
    clean = strip_tags(text)
    if href and clean and len(clean) > 10 and ('/blog/' in href or '/post/' in href):
        if not href.startswith('http'):
            href = urllib.parse.urljoin("https://adguard-dns.io/en/blog/", href)
        blog_links.append((clean, href))
print(f"Found {len(blog_links)} blog post links:")
for clean, href in blog_links[:20]:
    print(f"  {clean[:80]} -> {href}")

# Also check for DNS privacy tags/pages
privacy_tags = re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', dns_blog_html, re.DOTALL)
print("\nPrivacy/DNS-related links:")
for href, text in privacy_tags:
    clean = strip_tags(text)
    if any(k in clean.lower() for k in ['dns', 'privacy', 'doh', 'doq', 'over', 'encrypt', 'secure']):
        print(f"  {clean[:80]} -> {href}")

# ── 3. AdGuard Research tag ─────────────────────────────────────────────
print("\n" + "=" * 70)
print("ADGUARD RESEARCH TAG")
print("=" * 70)
research_html = fetch_url("https://adguard.com/en/blog/tag/adguard-research.html")
print(f"Fetched ({len(research_html)} bytes)\n")
links2 = re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', research_html, re.DOTALL)
for href, text in links2:
    clean = strip_tags(text)
    if href and clean and '/blog/' in href and len(clean) > 10:
        if not href.startswith('http'):
            href = urllib.parse.urljoin("https://adguard.com/en/blog/", href)
        print(f"  {clean[:80]} -> {href}")
