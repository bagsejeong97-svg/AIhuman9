# day83_application.py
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
DB_PATH = BASE / "reservations.db"


def seed():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DROP TABLE IF EXISTS reservations")
        conn.execute(
            "CREATE TABLE reservations (id INTEGER PRIMARY KEY, "
            "facility TEXT, booked_at TEXT, people INTEGER)"
        )
        data = [
            ("체육관", "2026-09-01", 5),
            ("수영장", "2026-09-02", 3),
            ("체육관", "2026-09-03", 7),
            ("테니스장", "2026-09-05", 2),
            ("수영장", "2026-10-01", 4),
            ("수영장", "2026-10-06", 2),
            ("체육관", "2026-10-08", 8),
            ("테니스장", "2026-10-10", 2),
            ("체육관", "2026-10-11", 5),
        ]
        conn.executemany(
            "INSERT INTO reservations (facility, booked_at, people) VALUES (?, ?, ?)",
            data,
        )


QUERIES = {
    # 시설별 예약
    "facility_reservations": """
        SELECT facility, COUNT(*) AS reservation_count
        FROM reservations
        GROUP BY facility
    """,
    # 월별 예약
    "month_reservations": """
        SELECT substr(booked_at, 1, 7) AS month,
               COUNT(*) AS reservation_count
        FROM reservations
        GROUP BY substr(booked_at, 1, 7)
    """,
}


def connect_readonly():

    uri = "file:" + quote(str(DB_PATH)) + "?mode=ro"  # ro: read only 읽기 전용 모드

    conn = sqlite3.connect(uri, uri=True)
    conn.execute("PRAGMA query_only = ON")  # 데이터 변경 SQL 추가 차단
    conn.row_factory = sqlite3.Row  # 조회 결과를 컬럼명으로 접근 가능하도록 하는 설정

    return conn


def execute_approved(query_id):

    if query_id not in QUERIES:
        raise ValueError("승인되지 않은 쿼리 ID")

    sql = QUERIES[query_id]

    with connect_readonly() as conn:
        rows = [dict(row) for row in conn.execute(sql).fetchall()]

    return rows


def classify_question(question):

    text = question.strip().replace(" ", "")

    if "시설별" in text and "예약" in text:
        return {"query_id": "facility_reservations"}

    if "월별" in text and "예약" in text:
        return {"query_id": "month_reservations"}

    raise ValueError("지원하지 않는 질문 유형임")


@tool
def reservations_report(query_id: str) -> str:
    """시설별 및 월별 예약 통계 조회 설명"""

    payload = execute_approved(query_id)

    return json.dumps(payload, ensure_ascii=False)


def call_report(request):

    result = reservations_report.invoke(request)

    return json.loads(result)


def render_answer(rows):

    total = sum(row["reservation_count"] for row in rows)

    return {
        "rows": rows,
        "total": total,
    }


def build_chain():

    return (
        RunnableLambda(classify_question)
        | RunnableLambda(call_report)
        | RunnableLambda(render_answer)
    )


def main():
    seed()
    chain = build_chain()
    questions = ["시설별 예약", "월별 예약"]

    answers = chain.batch(questions)

    for question, answer in zip(questions, answers):
        pp("[질문]", question)
        pp("[조회 결과]", answer["rows"])
        pp("[총 예약 건수]", answer["total"])

        assert answer["total"] == 9, "예약 건수 불일치"
        pp("[검증 완료]")

    try:
        chain.invoke("예약 삭제")
    except ValueError as exc:
        pp("[정상 거부]", str(exc))


if __name__ == "__main__":
    main()
