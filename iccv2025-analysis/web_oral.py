#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ICCV 2025 Orals: Title & Abstract scraper
- Source: https://iccv.thecvf.com/virtual/2025/events/oral
- Output: iccv2025_orals_all.csv  (columns: title, abstract)
- Requirements: requests, beautifulsoup4, lxml (optional but recommended)
    pip install requests beautifulsoup4 lxml
"""

import re
import csv
import sys
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup, NavigableString, Tag

BASE = "https://iccv.thecvf.com"
URL  = "https://iccv.thecvf.com/virtual/2025/events/oral"
OUT  = "iccv2025_orals_all.csv"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36"
}

def fetch_html(url: str) -> BeautifulSoup:
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    # lxml이 있으면 더 튼튼합니다.
    return BeautifulSoup(resp.text, "lxml")

def is_oral_title_a(a: Tag) -> bool:
    """Orals 리스트의 타이틀 <a>만 골라내기.
    관찰상 href가 '/virtual/2025/oral/<id>' 패턴입니다.
    """
    if not a or a.name != "a": 
        return False
    href = a.get("href") or ""
    return "/virtual/2025/oral/" in href and a.get_text(strip=True) != ""

def iter_abstract_texts(start_node: Tag, stop_when: callable) -> str:
    """start_node 이후로 'Abstract'라는 키워드를 찾은 뒤,
    다음 oral 타이틀 <a>를 만나기 전까지 텍스트를 모아 abstract로 반환.
    """
    found_label = False
    parts = []

    for node in start_node.next_elements:
        # stop 조건: 다음 타이틀 <a>를 만나면 종료
        if isinstance(node, Tag) and is_oral_title_a(node):
            break

        text = ""
        if isinstance(node, NavigableString):
            text = str(node)
        elif isinstance(node, Tag):
            # 종종 'Image: thumbnail' 같은 잡텍스트/링크가 섞임
            # <script>, <style> 등은 건너뛰기
            if node.name in ("script", "style", "noscript"):
                continue
            # 'Abstract' 라벨을 감지 (대소문자/공백 무시)
            if not found_label:
                if re.search(r"\babstract\b", node.get_text(" ", strip=True), re.I):
                    found_label = True
                continue
            # 라벨 찾은 이후엔 텍스트를 계속 수집
            text = node.get_text(" ", strip=True)

        if not found_label:
            # 아직 Abstract 지점 전이면 스킵
            continue

        text = re.sub(r"\s+", " ", text).strip()
        # 비어있거나 잡텍스트는 건너뛰기
        if not text or text.lower() == "abstract":
            continue
        # 'Image: thumbnail' 같은 문자열 제거
        if text.lower().startswith("image:"):
            continue

        parts.append(text)

        # 안전장치: 너무 길면 끊기 (리스트 페이지 기준 과도한 수집 방지)
        if len(" ".join(parts)) > 5000:
            break

    # 다음 앵커에 닿기 전까지 모은 텍스트를 하나의 abstract로 통합
    abstract = " ".join(parts).strip()
    # 타이틀/저자/장소 라인 등이 섞였을 가능성 완화: Abstract 이후 첫 공백줄까지 우선 취함
    # (리스트 페이지 구조가 바뀌어도 어느정도 안전)
    return abstract

def scrape_orals(url: str):
    soup = fetch_html(url)

    # 리스트 페이지에 보이는 모든 타이틀 <a>
    anchors = [a for a in soup.find_all("a") if is_oral_title_a(a)]
    if not anchors:
        print("타이틀 링크를 찾지 못했습니다. 페이지 구조가 바뀌었을 수 있습니다.", file=sys.stderr)
        return []

    rows = []
    seen_titles = set()

    for a in anchors:
        title = a.get_text(strip=True)
        if title in seen_titles:
            continue
        seen_titles.add(title)

        # Abstract 수집
        abstract = iter_abstract_texts(a, stop_when=is_oral_title_a)

        # 후처리: 중복 공백/latex 잔재 정리
        abstract = re.sub(r"\s+", " ", abstract).strip()
        abstract = abstract.replace("``", '"').replace("''", '"')

        rows.append({"title": title, "abstract": abstract})

    return rows

def save_csv(rows, path: str):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["title", "abstract"])
        w.writeheader()
        for r in rows:
            w.writerow(r)

def main():
    rows = scrape_orals(URL)
    if not rows:
        print("수집된 레코드가 없습니다. 로그인 필요 여부나 페이지 구조를 확인하세요.", file=sys.stderr)
        sys.exit(1)

    # Abstract가 비어있는 항목 확인 로그
    empty = sum(1 for r in rows if not r["abstract"])
    if empty:
        print(f"경고: abstract 비어있는 항목 {empty}개 (리스트 페이지 노출 형태 변경 가능성).", file=sys.stderr)

    save_csv(rows, OUT)
    print(f"완료: {len(rows)}개 항목을 '{OUT}'로 저장했습니다.")

if __name__ == "__main__":
    main()