# day76_challenge.py
# 전자상거래 상품 검색: 조건 필터, 최소 점수 및 세 가지 지표

import csv
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from util.print_util import pp, up

PRODUCTS = [
    ("P01", "키보드", 29000, True, "무선 키보드 사무용 조용한 타건"),
    ("P02", "키보드", 89000, True, "기계식 키보드 게임 RGB"),
    ("P03", "마우스", 20000, True, "무선 마우스 휴대용"),
    ("P04", "마우스", 65000, False, "게임 마우스 고감도"),
    ("P05", "모니터", 189000, True, "사무용 모니터 24인치"),
    ("P06", "모니터", 320000, True, "게임 모니터 고주사율"),
    ("P07", "헤드셋", 59000, True, "화상회의 헤드셋 마이크"),
    ("P08", "헤드셋", 99000, False, "게임 헤드셋 서라운드"),
    ("P09", "웹캠", 48000, True, "화상회의 웹캠 고화질"),
    ("P10", "스피커", 45000, True, "데스크톱 스피커 사무용"),
    ("P11", "키보드", 38000, False, "유선 키보드 사무용"),
]

QUERIES = [
    ("무선 키보드 사무용", ["P01"], "키보드", 50000),
    ("게임 모니터", ["P06"], "모니터", 400000),
    ("화상회의 헤드셋", ["P07"], "헤드셋", 70000),
    ("무선 마우스", ["P03"], "마우스", 30000),
    ("고화질 웹캠", ["P09"], "웹캠", 50000),
]

# ngram_range=(1,2): 연속 어절 조합을 포함해 상품 설명을 벡터화
vectorizer = TfidfVectorizer(ngram_range=(1, 2))

matrix = vectorizer.fit_transform([p[4] for p in PRODUCTS])


def search(query, k=3, category=None, stock=None, max_price=None, min_score=0.0):

    indices = [
        i
        for i, p in enumerate(PRODUCTS)
        if (category is None or p[1] == category)
        and (stock is None or p[3] == stock)
        and (max_price is None or p[2] <= max_price)
    ]

    if not indices:
        return []

    scores = cosine_similarity(vectorizer.transform([query]), matrix[indices]).ravel()

    ranked = sorted(
        zip(indices, scores), key=lambda item: (-item[1], PRODUCTS[item[0]][0])
    )

    # min_score=0이라도 무관한 0점 결과는 제외하여 잡음을 줄입니다.
    return [PRODUCTS[i][0] for i, score in ranked if score > max(0.0, min_score)][:k]


def evaluate(ids, gold):
    matched = len(set(ids) & set(gold))
    return {
        "hit": int(matched > 0),
        "recall": round(matched / len(gold), 3),
        "precision": round(matched / len(ids), 3) if ids else 0.0,
    }


def main():

    rows = []

    for k in (1, 3, 5):
        for mode in ("all", "stock_filtered"):
            for query, gold, category, budget in QUERIES:
                kwargs = (
                    {"category": category, "stock": True, "max_price": budget}
                    if mode == "stock_filtered"
                    else {}
                )

                ids = search(query, k=k, min_score=0.0, **kwargs)

                rows.append(
                    {
                        "query": query,
                        "k": k,
                        "mode": mode,
                        "results": ";".join(ids),
                        **evaluate(ids, gold),
                    }
                )

    output = Path(__file__).resolve().parent / "outputs"
    output.mkdir(exist_ok=True)

    with (output / "products_metrics.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    for k in (1, 3, 5):
        for mode in ("all", "stock_filtered"):
            group = [r for r in rows if r["k"] == k and r["mode"] == mode]
            pp(
                k,
                mode,
                {
                    metric: round(sum(row[metric] for row in group) / len(group), 3)
                    for metric in ("hit", "recall", "precision")
                },
            )

    pp("고가 상품 필터는 정답을 제외할 수 있으므로 정답 정의를 확인합니다.")


if __name__ == "__main__":
    main()


up(5)
