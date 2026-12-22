# day81_application.py
# 주제:[Application 과제 — 미술관 관람 PDF 비교]

# 목적: 협업 지침과 다른 전시 관람 PDF의 페이지별 메타데이터를 검증합니다.

# 입력: data/전시안내.pdf

# 요구사항:
# PyPDFLoader로 PDF를 읽고 각 페이지의 페이지 인덱스와 본문 길이를 출력합니다.
# chunk_size를 90, 180 두 가지로 설정하고 overlap=15로 분할합니다.
# 설정별 청크 개수·평균 길이·페이지별 청크 수를 비교합니다.
# 원문 source와 page가 모든 청크에 남아 있는지 검사합니다.
# 요약 결과를 output/museum_comparison.csv(UTF-8-SIG)로 저장합니다.

import csv
from collections import Counter
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from util.print_util import pp

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
OUT = BASE / "output" / "museum_comparison.csv"

loader = PyPDFLoader(str(BASE / "data" / "전시안내.pdf"))

docs = loader.load()

pp("미술관 페이지 확인")

for doc in docs:
    pp("페이지 인덱스: ", doc.metadata.get("page"), "글자 수: ", len(doc.page_content))

rows = []

for size in (90, 180):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=size, chunk_overlap=15, add_start_index=True
    )

    chunks = splitter.split_documents(docs)

    assert chunks, "청크가 생성되지 않음"

    assert all("source" in c.metadata and "page" in c.metadata for c in chunks), (
        "출처나 페이지 번호가 누락됨"
    )

    # 청크별 페이지 메타데이터 빈도수
    page_counts = Counter(c.metadata["page"] for c in chunks)  # 청크별 페이지 수

    # 청크 평균 문자 수
    avg = sum(len(c.page_content) for c in chunks) / len(chunks)

    pp(f"size = {size}: count={len(chunks)} mean = {avg:.1f}")

    for page, count in sorted(page_counts.items()):
        rows.append([size, page, count, round(avg, 1)])
        pp("페이지: ", page, "청크 수: ", count)

out = BASE / "output" / "museum_comparison.csv"
out.parent.mkdir(exist_ok=True)

with out.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["chunk_size", "page", "chunk_count", "overall_avg_len"])
    writer.writerows(rows)
