#!/usr/bin/env python3
"""Fixed: proper URL encoding for arXiv queries, retry Semantic Scholar,
fetch AdGuard blog via curl."""
import urllib.request, urllib.parse, json, xml.etree.ElementTree as ET, time

ns = {'a': 'http://www.w3.org/2005/Atom'}

def arxiv_search(query, label, max_results=8):
    print(f"\n{'=' * 70}")
    print(f"ARXIV: {label}")
    print(f"  Raw query: {query}")
    print(f"{'=' * 70}\n")
    encoded = urllib.parse.quote(query, safe='')
    url = f"https://export.arxiv.org/api/query?search_query={encoded}&sortBy=submittedDate&sortOrder=descending&max_results={max_results}"
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            data = resp.read()
        root = ET.fromstring(data)
        entries = root.findall('a:entry', ns)
        print(f"Found {len(entries)} paper(s):\n")
        for i, entry in enumerate(entries):
            title = entry.find('a:title', ns).text.strip().replace('\n', ' ')
            raw_id = entry.find('a:id', ns).text.strip()
            arxiv_id = raw_id.split('/abs/')[-1]
            published = entry.find('a:published', ns).text[:10]
            authors = ', '.join(a.find('a:name', ns).text for a in entry.findall('a:author', ns))
            summary = entry.find('a:summary', ns).text.strip()[:300]
            cats = ', '.join(c.get('term') for c in entry.findall('a:category', ns))
            print(f"{i+1}. [{arxiv_id}] {title}")
            print(f"   Authors: {authors}")
            print(f"   Published: {published} | Categories: {cats}")
            print(f"   Abstract: {summary}...")
            print(f"   URL: https://arxiv.org/abs/{arxiv_id}")
            print(f"   PDF: https://arxiv.org/pdf/{arxiv_id}")
            print()
    except Exception as e:
        print(f"  Error: {e}")

# Exact phrase searches
arxiv_search('"DNS-over-HTTPS" privacy', "DNS-over-HTTPS + privacy", 8)
arxiv_search('"DNS privacy"', "Exact phrase: DNS privacy", 8)
arxiv_search('"DNS-over-HTTPS" security', "DNS-over-HTTPS + security", 8)

# ── Semantic Scholar (retry with longer delay) ─────────────────────────────
print(f"\n{'=' * 70}")
print("SEMANTIC SCHOLAR: DNS privacy / DoH")
print(f"{'=' * 70}\n")
ss_url = (
    "https://api.semanticscholar.org/graph/v1/paper/search?"
    "query=DNS+privacy+DoH+DNS-over-HTTPS&limit=8&"
    "fields=title,authors,year,citationCount,externalIds,abstract,isOpenAccess,fieldsOfStudy"
)
for attempt in range(5):
    try:
        with urllib.request.urlopen(ss_url, timeout=30) as resp:
            ss_data = json.loads(resp.read())
        break
    except urllib.error.HTTPError as e:
        if e.code == 429 and attempt < 4:
            delay = 5 * (attempt + 1)
            print(f"  Rate limited (429), retrying in {delay}s... (attempt {attempt+1}/5)")
            time.sleep(delay)
        else:
            print(f"  Semantic Scholar error: {e}")
            ss_data = {'data': []}
            break
    except Exception as e:
        print(f"  Error: {e}")
        ss_data = {'data': []}
        break

papers = ss_data.get('data', [])
print(f"Found {len(papers)} paper(s):\n")
for i, p in enumerate(papers):
    title = p.get('title', 'N/A')
    year = p.get('year', 'N/A')
    citations = p.get('citationCount', 0)
    authors = ', '.join([a.get('name', '') for a in p.get('authors', [])[:4]])
    external = p.get('externalIds', {})
    arxiv_id = external.get('arXiv', 'N/A')
    abstract = (p.get('abstract') or 'No abstract available.')[:300]
    fields = ', '.join(p.get('fieldsOfStudy', []))
    print(f"{i+1}. {title}")
    print(f"   Year: {year} | Citations: {citations} | Fields: {fields}")
    print(f"   Authors: {authors}")
    print(f"   arXiv ID: {arxiv_id}")
    print(f"   Abstract: {abstract}")
    if arxiv_id != 'N/A':
        print(f"   URL: https://arxiv.org/abs/{arxiv_id}")
    print()

# ── AdGuard blog via curl ────────────────────────────────────────────────
print(f"\n{'=' * 70}")
print("ADGUARD BLOG / WEBSITE")
print(f"{'=' * 70}\n")
# Try RSS feeds
for feed_url in [
    "https://adguard.com/en/blog/rss/",
    "https://adguard.com/rss/",
    "https://adguard.com/blog/rss/",
]:
    try:
        req = urllib.request.Request(feed_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=15) as resp:
            content = resp.read().decode('utf-8', errors='replace')
        print(f"  RSS feed: {feed_url}")
        # Parse RSS
        try:
            root = ET.fromstring(content)
            items = root.findall('.//item')
            print(f"  Found {len(items)} items\n")
            for item in items[:8]:
                title = item.find('title')
                link = item.find('link')
                desc = item.find('description')
                pub_date = item.find('pubDate')
                if title is not None:
                    print(f"  • {title.text.strip()}")
                    if link is not None:
                        print(f"    URL: {link.text.strip()}")
                    if pub_date is not None:
                        print(f"    Date: {pub_date.text.strip()}")
                    if desc is not None:
                        # strip HTML tags
                        import re
                        text = re.sub('<[^>]+>', '', desc.text or '')[:200]
                        print(f"    Summary: {text.strip()}")
                    print()
        except ET.ParseError:
            print(f"  Could not parse XML. Raw preview:\n{content[:500]}\n")
        break
    except Exception as e:
        print(f"  {feed_url} -> Error: {e}")
        continue
