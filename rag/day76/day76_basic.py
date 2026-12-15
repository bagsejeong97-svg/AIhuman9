# day76_basic.py
# 관광지 텍스트 검색

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from util.print_util import pp, up

PLACES = [
    {"id": "T1", "region": "강원", "type": "해변", "text": "바다 해변 산책 일출"},
    {"id": "T2", "region": "강원", "type": "산", "text": "숲 등산 산책 계곡"},
    {"id": "T3", "region": "부산", "type": "해변", "text": "바다 산책 야경"},
    {"id": "T4", "region": "제주", "type": "해변", "text": "바다 해안길 산책"},
    {"id": "T5", "region": "서울", "type": "공원", "text": "도심 강변 자전거 산책"},
    {"id": "T6", "region": "경북", "type": "유적", "text": "유적 역사 산책"},
]

vectorizer = TfidfVectorizer(token_pattern=r"(?u)\b\w+\b")

matrix = vectorizer.fit_transform([p["text"] for p in PLACES])


def search(query, k=3, region=None):

    # 해당 지역 검색 후보
    allowed = [
        i for i, p in enumerate(PLACES) if region is None or p["region"] == region
    ]

    if not allowed:
        return []

    q_vector = vectorizer.transform([query])

    scores = cosine_similarity(q_vector, matrix[allowed]).ravel()

    ranking = sorted(zip(allowed, scores), key=lambda x: -x[1])

    return [(PLACES[i]["id"], round(float(score), 3)) for i, score in ranking[:k]]


def main():

    for k in [1, 3]:
        pp(f"전체 검색 k={k}: {search('바다 산책', k)}")

    pp("강원 지역 k=3: ", search("바다 산책", 3, region="강원"))
    pp("해설: 검색 개수를 늘리면 여러 후보를 함께 볼 수 있음")
    pp("해설: 지역 필터는 해당 지역의 문서만 남긴다")
    pp("해설: 단어 중복만으로 최종 적합성을 단정할 수 없음")


if __name__ == "__main__":
    main()


up(5)
