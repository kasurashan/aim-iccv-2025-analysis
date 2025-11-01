#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ICCV 2025 Awards Detail scraper (robust)
- Source: https://iccv.thecvf.com/virtual/2025/awards_detail
- Outputs:
  1) iccv2025_awards_detail.tsv (권장: 탭 구분, 엑셀/구글시트 안정)
  2) iccv2025_awards_detail.csv (옵션: 모든 필드 인용부호)
- Columns: award, title, authors, kind, link, location, thumbnail, abstract, event_id
- Requirements: requests, beautifulsoup4, lxml
    pip install requests beautifulsoup4 lxml
"""

import csv
import re
from urllib.parse import urljoin
from bs4 import BeautifulSoup, Tag
import requests

BASE = "https://iccv.thecvf.com"
URL  = "https://iccv.thecvf.com/virtual/2025/awards_detail"
OUT_TSV = "iccv2025_awards_detail.tsv"
OUT_CSV = "iccv2025_awards_detail.csv"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36"
}

def fetch_html(url: str) -> BeautifulSoup:
    s = requests.Session()
    s.headers.update(HEADERS)
    r = s.get(url, timeout=30)
    r.raise_for_status()
    return BeautifulSoup(r.text, "lxml")

def clean_text(t: str) -> str:
    if not t:
        return ""
    # 줄바꿈/복수 공백을 1칸으로 정리
    t = re.sub(r"\s+", " ", t)
    return t.strip()

def get_authors(card: Tag) -> str:
    for div in card.select("div.author-str"):
        txt = clean_text(div.get_text(" ", strip=True))
        if txt:
            return txt
    return ""

def get_location(card: Tag) -> str:
    p = card.select_one("p")
    if not p:
        return ""
    txt = clean_text(p.get_text(" ", strip=True))
    # [ Exhibit Hall I ] → Exhibit Hall I
    return re.sub(r"^\[\s*|\s*\]$", "", txt)

def get_abstract(card: Tag) -> str:
    det = card.select_one("details")
    if not det:
        return ""
    # details 내부 텍스트에서 'Abstract' 라벨 제거
    txt = det.get_text(" ", strip=True)
    txt = re.sub(r"^\s*Abstract\s*:?\s*", "", txt, flags=re.I)
    return clean_text(txt)

def iter_display_cards_in_order(container_td: Tag):
    """오직 바로 아래 자식들 중 .displaycards만 순서대로 수집 (DOM 순서 보존)"""
    for child in container_td.children:
        if isinstance(child, Tag):
            classes = child.get("class", [])
            if "displaycards" in classes:
                yield child

def parse_awards_table(soup: BeautifulSoup):
    rows = []
    # <table><tr><td>(상명)</td><td>(카드들)</td></tr> ...
    for tr in soup.select("table tr"):
        tds = tr.find_all("td", recursive=False)
        if len(tds) < 2:
            continue

        award = clean_text(tds[0].get_text(" ", strip=True))

        # 우측 칸의 바로 아래 자식들만 순서대로 보고, .displaycards만 추출
        for card in iter_display_cards_in_order(tds[1]):
            # event id
            event_id = ""
            cid = card.get("id") or ""
            m = re.search(r"event-(\d+)", cid)
            if m:
                event_id = m.group(1)

            a = card.select_one(".virtual-card a")
            if not a:
                continue

            title = clean_text(a.get_text(strip=True))
            link  = urljoin(BASE, a.get("href", ""))

            kind_el = card.select_one(".type_display_name_virtual_card")
            kind = clean_text(kind_el.get_text(" ", strip=True)) if kind_el else ""

            authors = get_authors(card)
            location = get_location(card)

            img = card.select_one("img")
            thumbnail = urljoin(BASE, img.get("src", "")) if img and img.get("src") else ""

            abstract = get_abstract(card)

            rows.append({
                "award": award,
                "title": title,
                "authors": authors,
                "kind": kind,
                "link": link,
                "location": location,
                "thumbnail": thumbnail,
                "abstract": abstract,
                "event_id": event_id
            })
    return rows

def save_tsv(rows, path: str):
    cols = ["award", "title", "authors", "kind", "link", "location", "thumbnail", "abstract", "event_id"]
    # 엑셀에서 열었을 때 가장 안전한 탭 구분 + UTF-8-SIG
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        for r in rows:
            w.writerow(r)

def save_csv_quote_all(rows, path: str):
    cols = ["award", "title", "authors", "kind", "link", "location", "thumbnail", "abstract", "event_id"]
    # 쉼표가 많은 텍스트(abstract) 방어: 전체 인용부호 + UTF-8-SIG
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter=",", quoting=csv.QUOTE_ALL)
        w.writeheader()
        for r in rows:
            w.writerow(r)

def main():
    soup = fetch_html(URL)
    rows = parse_awards_table(soup)
    print(f"parsed rows: {len(rows)}")
    save_tsv(rows, OUT_TSV)
    save_csv_quote_all(rows, OUT_CSV)
    print(f"Saved TSV: {OUT_TSV}")
    print(f"Saved CSV (quoted): {OUT_CSV}")

if __name__ == "__main__":
    main()
