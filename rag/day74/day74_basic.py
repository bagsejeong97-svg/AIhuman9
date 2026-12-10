# day74_basic.py
# 주제:
import re
from dataclasses import dataclass



@dataclass(frozen=True)
class Document:
    doc_id: str  # 문서 ID
    title: str   # 문서 제목
    text: str    # 문서 내용


records = [
    ("L1", "개관시간", "도서관 개관시간 월요일 금요일 08:00 22:00"),
    ("L2", "열람실", "열람실 좌석 예약 최대 3시간"),
    ("L3", "도서대출", "도서 대출 최대 5권"),
]


DOCS = [Document(docs_id, title, text) for docs_id, title, text in records]

def tokenize(text: str) -> list:
    return re.findall(r'[가-힣A-Za-z0-9]+', text.lower())

def retrieve(question, docs):
    q_words = set(tokenize(question))
    ranked = []

    for doc in docs:
        words = set(tokenize(doc.title + " " + doc.text))

        # 교집합 크기를 점수로 사용
        score = len(q_words & words)

        if score > 0:
            ranked.append((score, doc))

    # 점수 내림차순, doc_id 오름차순
    ranked.sort(key=lambda pair: (-pair[0], pair[1].doc_id))

    return ranked

def answer_with_rag(question, docs):
    ranked = retrieve(question, docs)

    if not ranked:
        return [], []

    return ranked, [doc.doc_id for score,doc in ranked]

def main():
    question = input("질문을 입력하세요: ")
    ranked, doc_ids = answer_with_rag(question, DOCS)

    print(f"질문: {question}")
    if not ranked:
        print("관련 문서가 없습니다.")
        return

    print(f"관련 문서 ID: {doc_ids}")
    print("검색 결과:")
    for score, doc in ranked:
        print(f"점수: {score},\n문서 ID: {doc.doc_id},\n제목: {doc.title},\n내용: {doc.text}")
    
if __name__ == "__main__":
    main()
    

















































