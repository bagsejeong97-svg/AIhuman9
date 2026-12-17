# day77_basic.py
# 주제:
import csv
import os
from pathlib import Path

from dotenv import load_dotenv

from util.print_util import pp

load_dotenv()


DOCS = [
    {
        "id": "L01",
        "title": "대출 안내",
        "text": "한 사람당 5권까지 14일간 대출할 수 있습니다.",
    },
    {
        "id": "L02",
        "title": "연체 안내",
        "text": "연체하면 연체 일수만큼 대출이 정지됩니다.",
    },
    {
        "id": "L03",
        "title": "반납 안내",
        "text": "외부 반납함은 24시간 이용할 수 있습니다.",
    },
]

KEYS = {"대출": "L01", "연체": "L02", "반납": "L03"}


def retrieve(query):
    ids = [doc_id for key, doc_id in KEYS.items() if key in query]
    unique_ids = list(dict.fromkeys(ids))  # 중복 제거하면서 등장 순서 유지
    return [doc for doc in DOCS if doc["id"] in unique_ids]


# 문서마다 식별자와 제목을 붙여 모델에 제공할 컨텍스트 생성하는 함수
def build_context(docs):
    if not docs:
        return "출처 없음"
    return "\n\n".join(f"[{doc['id']}] {doc['title']}\n{doc['text']}" for doc in docs)


def answer(question):
    docs = retrieve(question)

    if not docs:
        return "찾을수 없음"

    return "\n".join(f"{doc['text']} [{doc['id']}]" for doc in docs)


def main():
    questions = [
        "화장실이 어디야?",
        "한사람당 대출은 어떻게 진행되나?",
        "반납 언제해야대?",
        "연체하면 연체료 있어?",
    ]

    for question in questions:
        docs = retrieve(question)
        context = build_context(docs)
        pp(f"질문 : {question}")
        pp(f"출처 : {context} ")
        pp(f"답변 : {answer(question)}")


if __name__ == "__main__":
    main()
