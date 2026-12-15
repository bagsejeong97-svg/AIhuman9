# day76_application.py
# 주제:
import csv
import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from util.print_util import pp

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "app_outputs"

DOCS = [
    ("H1", "계정", "high", "계정 잠금 해제 인증"),
    ("H2", "계정", "low", "비밀번호 초기화 방법"),
    ("H3", "네트워크", "high", "와이파이 연결 장애"),
    ("H4", "네트워크", "high", "VPN 접속 오류 해결"),
    ("H5", "메일", "low", "메일 첨부파일 용량 제한"),
    ("H6", "메일", "high", "메일 수신 지연 점검"),
    ("H7", "PC", "low", "프린터 드라이버 설치"),
    ("H8", "PC", "high", "노트북 부팅 실패 복구"),
    ("H9", "네트워크", "low", "네트워크 공유폴더 권한"),
]

QUESTIONS = [
    ("VPN 접속 오류", ["H4"], "네트워크"),
    ("비밀번호 초기화", ["H2"], "계정"),
    ("메일 수신 지연", ["H6"], "메일"),
    ("프린터 드라이버", ["H7"], "PC"),
    ("와이파이 연결 장애", ["H3"], "네트워크"),
]

documents = [
    {
        "ticket_id": ticket_id,
        "service": service,
        "urgency": urgency,
        "text": text,
    }
    for ticket_id, service, urgency, text in DOCS
]

EVAL = [
    {
        "id": f"Q{i:02d}",  # 질문 ID 생성
        "query": query,  # 검색 질문
        "gold": gold,  # 정답 문서 ID
        "service": service,  # 서비스 필터 조건
    }
    for i, (query, gold, service) in enumerate(QUESTIONS, start=1)
]


# TF-IDF 기반 오프라인 검색기
class LocalRetriever:
    def __init__(self, documents):
        self.documents = list(documents)  # 문서 목록 저장

        self.vectorizer = TfidfVectorizer(
            token_pattern=r"(?u)\b\w+\b",  # 토큰 추출 패턴
            ngram_range=(1, 2),  # 단어 1개와 연속된 2개 조합
        )

        texts = [d["text"] for d in self.documents]  # 본문 추출
        self.matrix = self.vectorizer.fit_transform(texts)  # 희소 행렬 생성

    def invoke(self, query, k=3, filters=None):
        if k < 1:
            raise ValueError("k는 1 이상이어야 함")

        filters = filters or {}  # 필터 기본값 설정

        allowed = [
            i
            for i, d in enumerate(self.documents)
            if all(d.get(key) == value for key, value in filters.items())
        ]

        if not allowed:
            return []

        query_vector = self.vectorizer.transform([query])  # 질문 벡터화
        scores = cosine_similarity(query_vector, self.matrix[allowed]).ravel()

        ranking = sorted(
            zip(allowed, scores),
            key=lambda p: (-p[1], self.documents[p[0]]["ticket_id"]),
        )

        return [
            {**self.documents[i], "score": round(float(score), 4)}
            for i, score in ranking[:k]
        ]


def evaluate(retrieved_ids, gold_ids):
    gold = set(gold_ids)
    found = set(retrieved_ids)
    match_count = len(gold & found)
    hit = int(match_count > 0)
    recall = match_count / len(gold) if gold else 0.0
    return {"hit": hit, "recall": round(recall, 4)}


def write_csv(path, rows, fields):
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()  # 컬럼명 저장
        writer.writerows(rows)  # 데이터 저장


def run_experiments(retriever):
    detail = []  # 전체 질문별 검색 결과
    summary = []  # 실험별 평균 평가 결과

    experiments = [
        ("k1_all", 1, False),
        ("k3_all", 3, False),
        ("k1_service", 1, True),
        ("k3_service", 3, True),
    ]

    for name, k, use_service in experiments:
        rows = []  # 현재 실험 결과 저장

        for item in EVAL:
            filters = {"service": item["service"]} if use_service else {}

            result = retriever.invoke(item["query"], k=k, filters=filters)

            ids = [doc["ticket_id"] for doc in result]

            metrics = evaluate(ids, item["gold"])

            row = {
                "experiment": name,
                "question_id": item["id"],
                "query": item["query"],
                "k": k,
                "filter": json.dumps(filters, ensure_ascii=False),
                "retrieved_ids": ";".join(ids),
                "gold_ids": ";".join(item["gold"]),
                **metrics,
            }

            detail.append(row)  # 전체 실험 결과 저장
            rows.append(row)  # 현재 실험 결과 저장

        count = len(rows)  # 평가 질문 개수

        avg = {
            metric: round(sum(r[metric] for r in rows) / count, 4)
            for metric in ("hit", "recall")
        }

        summary.append(
            {
                "experiment": name,
                "k": k,
                "filter_enabled": use_service,
                **avg,
            }
        )

        pp(f"{name}: Hit@{k}={avg['hit']:.2f}, Recall@{k}={avg['recall']:.2f}")

    return detail, summary


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)

    retriever = LocalRetriever(documents)

    pp("[VPN접속 오류 검색 결과 , 네트워크]")

    for doc in retriever.invoke("vpn 접속 오류", k=3, filters={"service": "네트워크"}):
        pp(f"{doc['ticket_id']} | {doc['text']} | 점수 = {doc['score']}")

    detail, summary = run_experiments(retriever)

    fields = [
        "experiment",
        "question_id",
        "query",
        "k",
        "filter",
        "retrieved_ids",
        "gold_ids",
        "hit",
        "recall",
    ]

    write_csv(OUTPUT / "day76_application_retrieval_detail.csv", detail, fields)

    summary_fields = ["experiment", "k", "filter_enabled", "hit", "recall"]

    write_csv(OUTPUT / "day76_application_summary.csv", summary, summary_fields)
    pp("저장 경로 ", OUTPUT)


if __name__ == "__main__":
    main()
