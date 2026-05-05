#!/usr/bin/env python3
"""
Search arXiv papers and Semantic Scholar for paper discovery.
No dependencies — uses only Python stdlib.

Usage:
    python search_papers.py "query"
    python search_papers.py "query" --max 10 --sort date
    python search_papers.py --id 2410.07087
    python search_papers.py "query" --citations  # sort by citations via Semantic Scholar
"""

import argparse
import json
import sys
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET

ARXIV_NS = {'a': 'http://www.w3.org/2005/Atom'}
S2_FIELDS = "title,authors,year,citationCount,externalIds,abstract"


def search_arxiv(query, max_results=10, sort="relevance"):
    """Search arXiv API and return parsed results."""
    sort_map = {"relevance": "relevance", "date": "submittedDate"}
    params = urllib.parse.urlencode({
        "search_query": f"all:{query}",
        "max_results": max_results,
        "sortBy": sort_map.get(sort, "relevance"),
        "sortOrder": "descending",
    })
    url = f"https://export.arxiv.org/api/query?{params}"
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=30) as resp:
        root = ET.parse(resp).getroot()

    results = []
    for entry in root.findall('a:entry', ARXIV_NS):
        title = entry.find('a:title', ARXIV_NS).text.strip().replace('\n', ' ')
        arxiv_id = entry.find('a:id', ARXIV_NS).text.strip().split('/abs/')[-1]
        published = entry.find('a:published', ARXIV_NS).text[:10]
        authors = [a.find('a:name', ARXIV_NS).text for a in entry.findall('a:author', ARXIV_NS)]
        summary = entry.find('a:summary', ARXIV_NS).text.strip().replace('\n', ' ')
        cats = [c.get('term') for c in entry.findall('a:category', ARXIV_NS)]
        results.append({
            "title": title,
            "arxiv_id": arxiv_id,
            "published": published,
            "authors": authors,
            "summary": summary,
            "categories": cats,
        })
    return results


def search_semantic_scholar(query, limit=20):
    """Search Semantic Scholar and return results sorted by citations."""
    params = urllib.parse.urlencode({
        "query": query,
        "limit": limit,
        "fields": S2_FIELDS,
    })
    url = f"https://api.semanticscholar.org/graph/v1/paper/search?{params}"
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read())

    papers = data.get("data", [])
    papers.sort(key=lambda x: x.get("citationCount", 0), reverse=True)
    return papers


def get_arxiv_details(arxiv_id):
    """Get details for a specific arXiv paper."""
    url = f"https://export.arxiv.org/api/query?id_list={arxiv_id}"
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=30) as resp:
        root = ET.parse(resp).getroot()

    entry = root.find('a:entry', ARXIV_NS)
    if entry is None:
        return None

    title = entry.find('a:title', ARXIV_NS).text.strip().replace('\n', ' ')
    authors = [a.find('a:name', ARXIV_NS).text for a in entry.findall('a:author', ARXIV_NS)]
    summary = entry.find('a:summary', ARXIV_NS).text.strip().replace('\n', ' ')
    published = entry.find('a:published', ARXIV_NS).text[:10]
    cats = [c.get('term') for c in entry.findall('a:category', ARXIV_NS)]
    return {
        "title": title,
        "arxiv_id": arxiv_id,
        "published": published,
        "authors": authors,
        "summary": summary,
        "categories": cats,
    }


def format_authors(authors, max_show=3):
    """Format author list with truncation."""
    if len(authors) > max_show:
        return ", ".join(authors[:max_show]) + " et al."
    return ", ".join(authors)


def main():
    parser = argparse.ArgumentParser(description="Search arXiv and Semantic Scholar")
    parser.add_argument("query", nargs="?", help="Search query")
    parser.add_argument("--id", help="arXiv paper ID (e.g. 2410.07087)")
    parser.add_argument("--max", type=int, default=10, help="Max results (default: 10)")
    parser.add_argument("--sort", choices=["relevance", "date"], default="relevance", help="Sort order")
    parser.add_argument("--citations", action="store_true", help="Sort by citations via Semantic Scholar")
    args = parser.parse_args()

    if args.id:
        # Get specific paper
        details = get_arxiv_details(args.id)
        if details:
            print(f"Title: {details['title']}")
            print(f"Authors: {format_authors(details['authors'])}")
            print(f"Published: {details['published']}")
            print(f"Categories: {', '.join(details['categories'])}")
            print(f"arXiv: https://arxiv.org/abs/{args.id}")
            print(f"PDF: https://arxiv.org/pdf/{args.id}")
            print(f"\nAbstract:\n{details['summary']}")
        else:
            print(f"Paper {args.id} not found")
        return

    if not args.query:
        parser.print_help()
        return

    if args.citations:
        # Semantic Scholar search sorted by citations
        papers = search_semantic_scholar(args.query, args.max)
        for i, p in enumerate(papers):
            title = p.get("title", "N/A")
            year = p.get("year", "N/A")
            cites = p.get("citationCount", 0)
            arxiv_id = p.get("externalIds", {}).get("ArXiv", "N/A")
            authors = format_authors([a["name"] for a in p.get("authors", [])])
            abstract = (p.get("abstract") or "")[:300]
            print(f"{i+1}. [{cites} cites] {title}")
            print(f"   {authors} | {year} | arXiv: {arxiv_id}")
            print(f"   {abstract}...")
            print()
    else:
        # arXiv search
        results = search_arxiv(args.query, args.max, args.sort)
        for i, r in enumerate(results):
            print(f"{i+1}. [{r['arxiv_id']}] {r['title']}")
            print(f"   {format_authors(r['authors'])} | {r['published']} | {', '.join(r['categories'][:3])}")
            print(f"   {r['summary'][:300]}...")
            print()


if __name__ == "__main__":
    main()
