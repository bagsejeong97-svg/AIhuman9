# day83_basic.py
# 주제:
import json
import sqlite3  # sqlite 데이터베이스
import time
from pathlib import Path
from urllib.parse import quote  # 파일 경로 특수 문자를 URL 형식으로 변환

from langchain_core.runnables import RunnableLambda
from langchain_core.tools import tool  # 함수를 LangChain Tool로 등록

from util.print_util import pp

BASE = Path(__file__).resolve().parent
DB = BASE / "library.db"


def seed():
    """도서 목록과 대출 이력은 모두 가상의 자료입니다."""
    with sqlite3.connect(DB) as conn:
        conn.executescript(
            "DROP TABLE IF EXISTS loans; "
            "DROP TABLE IF EXISTS books; "
            "CREATE TABLE books (book_id INTEGER PRIMARY KEY, "
            "category TEXT, title TEXT); "
            "CREATE TABLE loans (loan_id INTEGER PRIMARY KEY, "
            "book_id INTEGER, loan_date TEXT);"
        )
        conn.executemany(
            "INSERT INTO books VALUES (?, ?, ?)",
            [
                (1, "과학", "별"),
                (2, "과학", "지구"),
                (3, "문학", "산책"),
                (4, "문학", "편지"),
                (5, "역사", "유적"),
            ],
        )
        conn.executemany(
            "INSERT INTO loans VALUES (?, ?, ?)",
            [(i, b, "2026-11-01") for i, b in enumerate([1, 1, 2, 3, 3, 4, 5, 5], 1)],
        )


def classify_question(question):
    text = question.strip().replace(" ", "")
    if "카테고리별" in text and "대출" in text:
        return {"query_id": "category_loans"}
    raise ValueError("지원하지 않는 ID")


QUERIES = {
    "category_loans": """
        SELECT books.category, COUNT(*) AS loan_count
        FROM loans
        JOIN books ON books.book_id = loans.book_id
        GROUP BY books.category
    """
}


def execute_approved(query_id):

    if query_id not in QUERIES:
        raise ValueError("승인되지 않은 ID")

    sql = QUERIES[query_id]

    with sqlite3.connect(DB) as conn:
        conn.row_factory = sqlite3.Row
        rows = [dict(row) for row in conn.execute(sql).fetchall()]

    return rows


@tool
def library_report(query_id: str) -> str:
    """카테고리별 도서 대출 집계 현황을 json으로 조회"""
    payload = execute_approved(query_id)

    return json.dumps(payload, ensure_ascii=False)


def main():
    seed()
    query = "카테고리별 대출"
    request = classify_question(query)

    results = library_report.invoke(request)
    pp(results)

    try:
        library_report.invoke({"query_id": "unknown"})
    except ValueError as exc:
        pp("[정상 거부]", str(exc))


if __name__ == "__main__":
    main()
