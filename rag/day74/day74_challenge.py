# day74_challenge.py
# 주제:
import re
from dataclasses import dataclass

@dataclass(frozen=True)
class Document:
    doc_id: str  # 문서 ID
    title: str   # 문서 제목
    text: str    # 문서 내용


# 지식베이스
documents = [
    ("T1", "기차 플랫폼", "기차 출발 플랫폼은 3번입니다."),
    ("T2", "수하물 보관", "수하물 보관은 안내데스크에서 신청합니다."),
    ("T3", "셔틀버스 간격", "셔틀버스 운행 간격은 20분입니다."),
]

DOCS = [Document(doc_id, title, text)
        for doc_id, title, text in documents]


# 평가용 질문 및 기대 문서 ID
tests = [
    ("기차 플랫폼", "T1"),
    ("수하물 보관", "T2"),
    ("셔틀버스 간격", "T3"),
    ("식사 메뉴", None),
]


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


def evaluate(tests, docs):
    correct = 0
    incorrect = 0
    for question, expected_doc_id in tests:
        ranked = retrieve(question, docs)
        if not ranked:
            top_doc_id = None

            if expected_doc_id is None:
                correct += 1
                result = "정답"
            else:
                incorrect += 1
                result = "오답"
        else:
            top_doc_id = ranked[0][1].doc_id
            if top_doc_id == expected_doc_id:
                correct += 1
                result = "정답"
            else:
                incorrect += 1
                result = "오답"
        print(f" 질문: {question}")
        print(f" 예상 문서 ID: {expected_doc_id}")
        print(f" 검색된 문서 ID: {top_doc_id}")
        print(f" 결과: {result}")
        print('------------------------------')
    total = len(tests)
    accuracy = correct / total * 100
    print('==============================')
    print(f" 총 질문 수: {total}")
    print(f" 정답 수: {correct}")
    print(f" 오답 수: {incorrect}")
    print(f" 정확도: {accuracy:.2f}%")
    print('==============================')

def main():
    evaluate(tests, DOCS)

if __name__ == "__main__":
    main()    





























