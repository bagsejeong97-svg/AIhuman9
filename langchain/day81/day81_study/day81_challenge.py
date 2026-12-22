# day81_challenge.py
# 주제:[Challenge 과제 — 서비스 장애 보고서 전처리 파이프라인]

# 목적: 강의에서 사용하지 않은 장애 보고서 여러 건을 독립적으로 처리합니다.

# 입력: data/장애보고서_A.txt, _B.txt, _C.txt

# 요구사항:
# 파일명을 오름차순으로 정렬하여 TextLoader로 읽습니다.
# 파일별 metadata에 incident_id, domain='operations'를 추가합니다.
# chunk_size=90, chunk_overlap=15로 분할합니다.
# 청크별 고유 chunk_id와 source, start_index를 유지합니다.
# 비어 있는 청크가 있으면 제외하고, 원본별 청크 개수를 검증합니다.
# 출력: output/incidents_chunks.jsonl 및 output/incidents_report.csv.
# 재실행 시 같은 입력이면 동일한 chunk_id 순서가 유지되도록 구현합니다.

import csv
import json
from collections import Counter
from pathlib import Path

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from util.print_util import pp

BASE = Path(__file__).resolve().parent
paths = sorted((BASE / "data").glob("장애보고서_*.txt"))

assert len(paths) == 3, "입력 장애 보고서 건수를 확인"

docs = []
for path in paths:  # 파일 수 만큼 반복
    loader = TextLoader(str(path), encoding="utf-8")
    loaded = loader.load()
    for doc in loaded:  # 각 문서에 메타데이터 추가
        doc.metadata["incident_id"] = path.stem  # 파일명 기반 식별자
        doc.metadata["domain"] = "operations"
        docs.append(doc)

splitter = RecursiveCharacterTextSplitter(
    chunk_size=90, chunk_overlap=15, add_start_index=True
)

chunks = [item for item in splitter.split_documents(docs) if item.page_content.strip()]

for i, chunk in enumerate(chunks, start=1):
    chunk.metadata["chunk_id"] = f"INC-{i:04d}"  # INC-0001, INC-0002 ...
    assert "source" in chunk.metadata  # 출처 여부 확인
    assert "start_index" in chunk.metadata  # 각 청크의 문서상 시작인덱스 여부 검사

counts = Counter(c.metadata["incident_id"] for c in chunks)

assert all(counts[path.stem] > 0 for path in paths), "문서별 청크 누락"

out_dir = BASE / "output"
out_dir.mkdir(exist_ok=True)
jsonl_file = out_dir / "incidents_chunks.jsonl"

with jsonl_file.open("w", encoding="utf-8") as f:
    for chunk in chunks:
        record = {"text": chunk.page_content, "metadata": chunk.metadata}
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

report_file = out_dir / "incidents_report.csv"

with report_file.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerows(["incident_id", "chunk_count"])
    for key, count in sorted(counts.items()):
        writer.writerow([key, count])

pp("보고서 처리 결과")
pp("원본 파일 수: ", len(paths), "청크 수: ", len(chunks))
pp("파일별 청크: ", dict(counts))
pp("JSONL: ", jsonl_file)
pp("CSV : ", report_file)
