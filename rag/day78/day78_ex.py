# day78_ex.py
# 외부 CSV, JSON 로딩 > 변경 감지 > 검색 > 근거 응답
import csv
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from util.print_util import pp

ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / 'data' / 'support_faq.csv'
JSON_PATH = ROOT / 'data' / 'support_notice.json'
STATE_PATH = ROOT / 'data' / 'source_state.json'
REPORT_PATH = ROOT / 'data' / 'query_report.json'


# 다양한 외부 소스를 정규화 하기 위한 데이터 클래스
@dataclass(frozen=True)
class Record:
    doc_id: str      # 문서ID
    category: str    # 카테고리
    text: str        # 내용 텍스트
    source: str      # 출처
    updated_at: str  # 최종수정일시


# CSV 로드 함수
def load_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as file:
        rows = list(csv.DictReader(file))
    required = {'id', 'category', 'question', 'answer', 'updated_at'}
    if not rows or not required.issubset(rows[0]):
        raise ValueError(f'행이 없거나 필수 컬럼이 없음: {path.name}')
    return [
        Record(
            row['id'],
            row['category'],
            f"질문: {row['question']} 답변: {row['answer']}",
            path.name,
            row['updated_at']
        )
        for row in rows
    ]


# JSON 로드 함수
def load_json(path):
    with path.open(encoding='utf-8') as file:
        rows = json.load(file)
    if not isinstance(rows, list):
        raise ValueError('JSON이 배열 형태가 아님')
    required = {'id', 'category', 'title', 'content', 'updated_at'}
    if any(not isinstance(row, dict) or not required.issubset(row) for row in rows):
        raise ValueError('각 행이 객체 형태가 아니거나 객체가 필수 프라퍼티로 구성되지 않음')
    return [
        Record(
            str(row['id']),
            str(row['category']),
            f"제목: {row['title']} 내용: {row['content']}",
            path.name,
            str(row['updated_at'])
        )
        for row in rows
    ]


# 변경 감지를 위해 해시 생성 함수
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()  # 16진수 64자리 해시 값


# 상태 JSON 읽는 함수
def read_state(path):
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        return {}


# 임시 파일에 쓴 다음 최종 파일을 교체하는 함수
def write_json_automic(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(path)


# 해시를 비교해 변경된 소스를 보고하고 전체 인덱스를 재구성 하는 함수
def ingest(paths):
    previous = read_state(STATE_PATH)  # 이전
    current = {str(path.name): digest(path) for path in paths}  # 현재

    for name, sha in current.items():
        pp(f'파일명: {name}')
        pp(f'이전 해시값: {previous.get(name)}')
        pp(f'혀재 해시값: {sha}')
        pp(f'변경 여부:{previous.get(name) != sha}')

    changed = [name for name, sha in current.items() if previous.get(name) != sha]  # 해시비교
    rows = []
    for path in paths:
        rows.extend(load_csv(path) if path.suffix == '.csv' else load_json(path))
    ids = [r.doc_id for r in rows]
    if len(ids) != len(set(ids)):
        raise ValueError('문서ID 중복')
    write_json_automic(STATE_PATH, current)
    return rows, changed


class LocalIndex:
    def __init__(self, rows):
        if not rows:
            raise ValueError('인덱스를 생성할 문서가 없음')
        # 구조
        self.rows = rows
        self.vectorizer = TfidfVectorizer(analyzer='char', ngram_range=(2, 4))
        self.matrix = self.vectorizer.fit_transform([row.text for row in rows])

    # 서치 메서드
    def search(self, question, k=3, min_score=0.20):
        if not question.strip() or k < 1:
            return []
        query_vec = self.vectorizer.transform([question])
        scores = cosine_similarity(query_vec, self.matrix)[0]
        ordered = scores.argsort()[::-1][:k]
        return [
            (self.rows[i], float(scores[i]))
            for i in ordered
            if float(scores[i]) >= min_score
        ]


# 근거가 없으면 답변을 유보하고, 근거가 있으면 원문을 인용하는 함수
def grounded_answer(question, matches):
    if not matches:
        return {
            'question': question,
            'answer': '연결된 자료에서 근거를 찾지 못함',
            'citations': [],
            'status': 'no_evidence'
        }
    best, score = matches[0]
    return {
        'question': question,
        'answer': best.text,
        'citations': [{
            'id': best.doc_id,
            'source': best.source,
            'score': round(score, 3)
        }],
        'status': 'grounded_extract'
    }


# 생성기를 교체 가능한 구조로 연결하는 파이프라인 함수
def run_pipeline(question, index, generator=None):
    matches = index.search(question, k=3, min_score=0.20)
    strategy = generator or grounded_answer
    result = strategy(question, matches)
    result['retrived'] = len(matches)
    return result


# 실행되는 main 함수 =================================================================================
def main():
    #[학인용]
    # pp(load_csv(CSV_PATH)) # csv 잘 가져오는지
    # pp(load_json(JSON_PATH)) # json 잘 익어 오는지
    # 변경 감지에 쓰는 해시값
    # pp(digest(CSV_PATH)) # cab7a77a143b60badde3197c7856d38812ff935e7bf061cd996bc7074c8c8a26 처음 문서 받을떄 해시
    # pp(digest(JSON_PATH)) # 5886067b14bbaf0600df7e300a523e3af151bb9be2cf227cc87d9984f0bbd01e 처음 문서 받을떄 해시
    pp('[1] 외부 CSV / JSON 수집 및 변경 감지')
    try:
        rows, changed = ingest([CSV_PATH, JSON_PATH])
    except (OSError, ValueError, json.JSONDecodeError) as error:
        pp(f'수집 중단:{error}')
        return

    pp(f"문서 수: {len(rows)} / 변경 소스:{changed or '없음'}")
    pp('[2] 문자 n-gram TF-IDF 검색 인뎃스 구성')
    index = LocalIndex(rows)
    questions = [
        '영수증 어디에서 받나요?',
        '배송지를 바꿀 수 있나요?',
        '고객센터 몇 시까지 하나요?',
        '비밀번호는 어디에서 바꾸나요?'
    ]
    reports = []
    pp('[3] 질문 > 검색 > 근거 응답 > 출처')
    for question in questions:
        result = run_pipeline(question, index)
        pp(f'질문:{question}')
        pp(result)
        reports.append(result)

    write_json_automic(REPORT_PATH, reports)
    pp(f'[4] 결과 저장: {REPORT_PATH.relative_to(ROOT)}')
    pp('[5] CSV 또는 JSON을 수정한 뒤 다시 실행해 변경 소스 확인')


if __name__ == '__main__':
    main()

