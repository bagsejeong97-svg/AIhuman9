# day78_challenge.py
# 주제:[Challenge | 공공시설 운영 RAG 게이트웨이]

# 주제: 체육시설 및 주차장 운영 안내 (본 실습과 다른 시설 운영 도메인)

# 목표: 검색→접근 권한 필터→답변→출처의 API 독립형 파이프라인 구현.

# 조건:
# data/facility_docs.json 자료를 로드하세요.
# 공개(public) 문서만 검색할 수 있도록 필터하세요.
# 질문 내 단어를 기준으로 문서와 매칭해 상위 2개를 검색하세요.
# 근거가 없거나 질문이 비어 있으면 안전한 실패 응답을 반환하세요.
# 응답에 문서 id와 source를 포함하고 JSON 리포트를 생성하세요.
# 로드한 데이터에 비공개 문서가 있어도 답변에 노출되지 않아야 합니다.
# 외부 생성기를 향후 연결할 수 있도록 answer(question, retriever)로 설계하세요.
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS_PATH = ROOT / 'data' / 'facility_docs.json'
REPORT_PATH = ROOT / 'output' / 'facility_report.json'


def load_public_documents(path):
    with path.open(encoding='utf-8') as file:
        documents = json.load(file)

    if not isinstance(documents, list):
        raise ValueError('시설 문서가 배열 형태가 아님')

    public_documents = []

    for document in documents:
        if not isinstance(document, dict):
            raise ValueError('시설 문서 항목이 객체 형태가 아님')

        if document.get('access') != 'public':
            continue

        required = {'id', 'source', 'title', 'content'}
        if not required.issubset(document):
            raise ValueError('공개 문서에 필수 항목이 없음')

        public_documents.append(document)

    return public_documents


def make_retriever(documents):
    def retrieve(question):
        words = re.findall(r'[가-힣A-Za-z0-9]+', question.lower())

        if not words:
            return []

        matches = []

        for document in documents:
            text = f"{document['title']} {document['content']}".lower()
            score = sum(1 for word in words if word in text)

            if score > 0:
                matches.append((document, score))

        matches.sort(key=lambda item: item[1], reverse=True)
        return matches[:2]

    return retrieve


def answer(question, retriever):
    if not question.strip():
        return {
            'question': question,
            'status': 'empty_question',
            'answer': '질문을 입력해 주세요.',
            'citations': []
        }

    matches = retriever(question)

    if not matches:
        return {
            'question': question,
            'status': 'no_evidence',
            'answer': '공개된 자료에서 근거를 찾지 못했습니다.',
            'citations': []
        }

    best_document, best_score = matches[0]

    return {
        'question': question,
        'status': 'grounded_extract',
        'answer': best_document['content'],
        'citations': [
            {
                'id': document['id'],
                'source': document['source'],
                'score': score
            }
            for document, score in matches
        ]
    }


def save_report(results):
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with REPORT_PATH.open('w', encoding='utf-8') as file:
        json.dump(results, file, ensure_ascii=False, indent=2)


def main():
    try:
        public_documents = load_public_documents(DOCS_PATH)
        retriever = make_retriever(public_documents)

        questions = [
            '체육시설 운영 시간은 언제인가요?',
            '주차장 이용 방법은 무엇인가요?',
            ''
        ]

        results = []

        for question in questions:
            result = answer(question, retriever)
            results.append(result)
            print(result)

        save_report(results)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f'처리 중단: {error}')
        return

    print(f'보고서 저장: {REPORT_PATH}')


if __name__ == '__main__':
    main()