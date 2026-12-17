# day78_basic.py
# 주제:[Basic | 도서관 자료 통합 검색] | 도서관 좌석·대출·반납 안내 (본 실습의 고객지원 FAQ와 다른 도메인)
# 목표: 도서관 규정 CSV와 공간 공지 JSON을 읽어 통합 검색합니다.

import csv
import json
from dataclasses import dataclass
from pathlib import Path

from util.print_util import pp

# 조건:
# data/library_rules.csv와 data/library_notice.json을 읽으세요.
# 각 문서에 source 필드를 부여하고 목록으로 합치세요.
# 검색어를 입력해 해당 문자열이 들어 있는 문서만 출력하세요.
# 결과에 title, source를 반드시 표시하세요.
# 검색 결과가 없으면 '자료 없음'이라고 출력하세요.

ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / 'data' / 'library_rules.csv'
JSON_PATH = ROOT / 'data' / 'library_notice.json'


@dataclass(frozen=True)
class Record:
    id: str
    title: str
    content: str
    source: str


def load_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as file:
        rows = list(csv.DictReader(file))

    required = {'id', 'title', 'content'}
    if not rows or not required.issubset(rows[0]):
        raise ValueError(f'행이 없거나 필수 컬럼이 없음: {path.name}')

    return [
        Record(
            row['id'],
            row['title'],
            row['content'],
            path.name
        )
        for row in rows
    ]


def load_json(path):
    with path.open(encoding='utf-8') as file:
        rows = json.load(file)

    if not isinstance(rows, list):
        raise ValueError('JSON이 배열 형태가 아님')

    required = {'id', 'title', 'content'}
    if any(not isinstance(row, dict) or not required.issubset(row) for row in rows):
        raise ValueError('각 행이 객체 형태가 아니거나 필수 항목이 없음')

    return [
        Record(
            str(row['id']),
            str(row['title']),
            str(row['content']),
            path.name
        )
        for row in rows
    ]


def search_documents(records, query):
    query = query.strip()
    if not query:
        return []

    return [
        record
        for record in records
        if query in record.title or query in record.content
    ]


def main():
    csv_records = load_csv(CSV_PATH)
    json_records = load_json(JSON_PATH)
    records = csv_records + json_records

    queries = [
        '열람실',
        '스터디룸',
        '화장실',
        '신고',
        '분실',
        '대출'
    ]

    for query in queries:
        pp(f'검색어: {query}')
        results = search_documents(records, query)

        if not results:
            pp('자료 없음')
            continue

        for record in results:
            pp(f'제목: {record.title}')
            pp(f'출처: {record.source}')
            pp(f'내용: {record.content}')


if __name__ == '__main__':
    main()