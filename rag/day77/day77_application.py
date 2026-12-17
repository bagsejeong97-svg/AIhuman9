# day77_application.py
# 주제:
import csv
import os
from pathlib import Path

from dotenv import load_dotenv

from util.print_util import pp

load_dotenv()

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)


DOCS = [
    {"id": "P01", "title": "좌석", "text": "좌석 변경은 공연 2일 전까지 가능합니다."},
    {"id": "P02", "title": "취소", "text": "취소 수수료는 공연 7일 전까지 0원입니다."},
    {"id": "P03", "title": "입장", "text": "입장은 공연 30분 전부터 가능합니다."},
    {"id": "P04", "title": "물품", "text": "객석 안에 음식물 반입은 금지됩니다."},
]

TESTS = [
    ("좌석 변경 가능 시점?", "좌석", "P01", "2일 전"),
    ("좌석 변경은 언제까지?", "좌석", "P01", "2일 전"),
    ("취소 수수료 무료 시점?", "취소", "P02", "7일 전"),
    ("입장 시작 시간?", "입장", "P03", "30분 전"),
    ("음식물 반입 가능 여부?", "음식물", "P04", "금지"),
    ("객석 음식물 규정?", "잘못된 검색어", "P04", "금지"),
]

INDEX = {"좌석": "P01", "취소": "P02", "입장": "P03", "음식물": "P04"}


def retrieve(query):
    ids = [doc_id for key, doc_id in INDEX.items() if key in query]
    unique_ids = list(dict.fromkeys(ids))  # 중복 제거하면서 등장 순서 유지
    return [doc for doc in DOCS if doc["id"] in unique_ids]


# 문서마다 식별자와 제목을 붙여 모델에 제공할 컨텍스트 생성하는 함수
def build_context(docs):
    if not docs:
        return "출처 없음"
    return "\n\n".join(f"[{doc['id']}] {doc['title']}\n{doc['text']}" for doc in docs)


def answer(query):
    docs = retrieve(query)

    if not docs:
        return "찾을수 없음"

    return "\n".join(f"{doc['text']} [{doc['id']}]" for doc in docs)


def evaluate_one(item, docs, answer):
    question, query, expected_id, expected_phrase = item

    retrieval_ok = any(d["id"] == expected_id for d in docs)
    answer_ok = expected_phrase in answer
    citation_ok = f"[{expected_id}]" in answer

    return {
        "question": question,
        "expected_id": expected_id,
        "retrieval_ok": int(retrieval_ok),
        "answer_ok": int(answer_ok),
        "citation_ok": int(citation_ok),
        "answer": answer,
    }


def run_evaluation():
    rows = []
    for item in TESTS:
        query = item[1]
        docs = retrieve(query)
        response = answer(query)
        row = evaluate_one(item, docs, response)
        rows.append(row)
    return rows


def save_results(rows):
    file = OUT / "application_eval.csv"
    with file.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    n = len(rows)
    pp(f"검색 적중률 : {sum(r['retrieval_ok'] for r in rows) / n:.1%}")
    pp(f"핵심 답변 포함률 : {sum(r['answer_ok'] for r in rows) / n:.1%}")
    pp(f"출처 일치율 : {sum(r['citation_ok'] for r in rows) / n:.1%}")
    pp(f"CSV 저장 : {file}")


def main():
    rows = run_evaluation()
    for row in rows:
        pp(row)
    save_results(rows)


if __name__ == "__main__":
    main()
