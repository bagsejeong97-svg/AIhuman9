# day76_ex.py
# Retriever의 Top-k, 메타데이터 필터, 검색 품질 평가

import csv
import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from util.print_util import pp, up

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "outputs"

DOCS = [
    {
        "id": "D01",
        "title": "등록금 분납",
        "category": "등록",
        "status": "active",
        "year": 2026,
        "text": "등록금 분납 신청 기간과 납부 회차를 학사포털에서 확인합니다.",
    },
    {
        "id": "D02",
        "title": "수강 정정",
        "category": "수업",
        "status": "active",
        "year": 2026,
        "text": "수강 정정 기간에 과목을 변경하고 시간표를 확인합니다.",
    },
    {
        "id": "D03",
        "title": "장학금 신청",
        "category": "장학",
        "status": "active",
        "year": 2026,
        "text": "장학금 신청 서류는 재학증명서와 소득 관련 증빙입니다.",
    },
    {
        "id": "D04",
        "title": "장학금 지급",
        "category": "장학",
        "status": "active",
        "year": 2026,
        "text": "장학금 지급 일정과 지급 계좌는 장학 게시판에 공지됩니다.",
    },
    {
        "id": "D05",
        "title": "졸업증명서",
        "category": "증명",
        "status": "active",
        "year": 2026,
        "text": "졸업증명서 발급은 온라인 증명서 서비스에서 가능합니다.",
    },
    {
        "id": "D06",
        "title": "재학증명서",
        "category": "증명",
        "status": "active",
        "year": 2026,
        "text": "재학증명서 발급 방법과 발급 수수료를 안내합니다.",
    },
    {
        "id": "D07",
        "title": "취업 상담",
        "category": "취업",
        "status": "active",
        "year": 2026,
        "text": "취업 상담 예약은 진로센터 사이트에서 진행합니다.",
    },
    {
        "id": "D08",
        "title": "현장실습",
        "category": "취업",
        "status": "active",
        "year": 2026,
        "text": "현장실습 지원 조건과 신청 기간을 안내합니다.",
    },
    {
        "id": "D09",
        "title": "지난 장학 공지",
        "category": "장학",
        "status": "archive",
        "year": 2024,
        "text": "지난 장학금 신청 서류 안내문으로 현재 적용되지 않습니다.",
    },
    {
        "id": "D10",
        "title": "등록금 반환",
        "category": "등록",
        "status": "active",
        "year": 2026,
        "text": "휴학 또는 자퇴 시 등록금 반환 기준을 확인합니다.",
    },
    {
        "id": "D11",
        "title": "강의 평가",
        "category": "수업",
        "status": "active",
        "year": 2026,
        "text": "강의 평가 참여 기간과 설문 작성 방법을 안내합니다.",
    },
    {
        "id": "D12",
        "title": "취업 특강",
        "category": "취업",
        "status": "active",
        "year": 2026,
        "text": "취업 특강 신청과 참석 확인서를 안내합니다.",
    },
]

EVAL = [
    {
        "id": "Q01",
        "query": "등록금 분납 신청 기간",
        "gold": ["D01"],
        "category": "등록",
    },
    {"id": "Q02", "query": "수강 정정 과목 변경", "gold": ["D02"], "category": "수업"},
    {"id": "Q03", "query": "장학금 신청 서류", "gold": ["D03"], "category": "장학"},
    {"id": "Q04", "query": "장학금 지급 계좌", "gold": ["D04"], "category": "장학"},
    {
        "id": "Q05",
        "query": "졸업증명서 온라인 발급",
        "gold": ["D05"],
        "category": "증명",
    },
    {
        "id": "Q06",
        "query": "재학증명서 발급 수수료",
        "gold": ["D06"],
        "category": "증명",
    },
    {"id": "Q07", "query": "취업 상담 예약", "gold": ["D07"], "category": "취업"},
    {"id": "Q08", "query": "현장실습 지원 조건", "gold": ["D08"], "category": "취업"},
    {"id": "Q09", "query": "등록금 반환 기준", "gold": ["D10"], "category": "등록"},
    {"id": "Q10", "query": "강의 평가 설문", "gold": ["D11"], "category": "수업"},
]


# TF-IDF를 사용한 오프라인 검색기 클래스
class LocalRetriever:
    def __init__(self, documents):
        self.documents = list(documents)
        self.vectorizer = TfidfVectorizer(
            token_pattern=r"(?u)\b\w+\b",  # 토큰 패턴
            ngram_range=(1, 2),  # 단어 1개나 연속된 단어 2개 조합을 추출
        )
        texts = [d["title"] + " " + d["text"] for d in self.documents]
        self.matrix = self.vectorizer.fit_transform(texts)  # 학습 후 희소 행렬 생성

    # 질문, 반환 개수 필터를 적용하는 메서드
    def invoke(self, query, k=3, filters=None):
        if k < 1:
            raise ValueError("k는 1 이상이어야 함")
        filters = filters or {}  # 필터가 없다면 전체 문서를 대상으로 검색
        # 문서의 메타데이터 필드가 모든 필터 조건과 같아야 검색에 포함
        allowed = [
            i
            for i, d in enumerate(self.documents)
            if all(d.get(key) == value for key, value in filters.items())
        ]
        if not allowed:
            return []
        query_vector = self.vectorizer.transform([query])  # 질문 벡터
        # 질문과 후보 문서 간 코사인 유사도 계산
        scores = cosine_similarity(query_vector, self.matrix[allowed]).ravel()
        ranking = sorted(
            zip(allowed, scores),
            # 점수 내림차순, id 오름차순 정렬
            key=lambda p: (-p[1], self.documents[p[0]]["id"]),
        )
        return [
            {**self.documents[i], "score": round(float(score), 4)}
            for i, score in ranking[:k]
        ]


# 정답 및 검색 결과 비율을 계산하는 함수
def evaluate(retrieved_ids, gold_ids):
    gold = set(gold_ids)
    found = set(retrieved_ids)
    match_count = len(gold & found)
    hit = int(match_count > 0)
    recall = match_count / len(gold) if gold else 0.0
    precision = match_count / len(retrieved_ids) if retrieved_ids else 0.0
    return {"hit": hit, "recall": round(recall, 4), "precision": round(precision, 4)}


def write_csv(path, rows, fields):
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def run_experiments(retriever):
    detail = []  # 질문별 검색 지표
    summary = []  # 실험 설정별 평균 지표
    experiments = [
        ("k1_all", 1, False),
        ("k3_all", 3, False),
        ("k5_all", 5, False),
        ("k3_category", 3, True),
    ]
    for name, k, use_category in experiments:
        rows = []
        for item in EVAL:
            filters = {"category": item["category"]} if use_category else {}
            result = retriever.invoke(item["query"], k=k, filters=filters)
            ids = [doc["id"] for doc in result]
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
            detail.append(row)
            rows.append(row)
        count = len(rows)
        avg = {
            metric: round(sum(r[metric] for r in rows) / count, 4)
            for metric in ("hit", "recall", "precision")
        }
        summary.append(
            {"experiment": name, "k": k, "filter_enabled": use_category, **avg}
        )
        pp(
            f"{name}: Hit={avg['hit']:.2f}, Recall={avg['recall']:.2f}, Precision={avg['precision']:.2f}"
        )
    return detail, summary


def main():

    OUTPUT.mkdir(parents=True, exist_ok=True)

    retriever = LocalRetriever(DOCS)

    pp("[검색 결과: 장학금 신청 서류]")

    for doc in retriever.invoke(
        "장학금 신청 서류", k=3, filters={"category": "장학", "status": "active"}
    ):
        pp(f"{doc['id']} | {doc['title']} | 점수={doc['score']}")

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
        "precision",
    ]

    write_csv(OUTPUT / "day76_retrieval_detail.csv", detail, fields)

    summary_fields = ["experiment", "k", "filter_enabled", "hit", "recall", "precision"]

    write_csv(OUTPUT / "day76_retrieval_summary.csv", summary, summary_fields)

    pp("상세/요약 검색 평가표 저장 완료: ", OUTPUT)


if __name__ == "__main__":
    main()


up(5)
