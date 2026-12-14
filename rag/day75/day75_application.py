# day75_application.py
# 주제: 여행지 안전 안내 / 문서 임베딩 및 영속 벡터 검색

import hashlib
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

from util.print_util import pp

ROOT = Path(__file__).resolve().parent
MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


# 청크 분할 함수
def split_text(text, size=100, overlap=20):

    # 분할 조건 검사
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("청크 사이즈와 오버랩 크기를 확인")

    # 중복 공백 제거
    text = " ".join(text.split())

    # 빈 문서 처리
    if not text:
        return []

    # 청크 이동 간격
    step = size - overlap

    return [text[i : i + size] for i in range(0, len(text), step)]


# 여행지 안전 안내 문서
TRAVEL = {
    "transport": (
        "지역 대중교통은 교통카드를 사용합니다. "
        "막차 시각은 교통기관의 공식 공지를 확인해야 합니다. "
        "늦은 밤에는 등록된 교통수단을 이용합니다. "
    )
    * 3,
    "emergency": (
        "해외에서 긴급 상황이 발생하면 현지 긴급번호를 확인하고 "
        "가까운 공공기관에 연락합니다. 여권을 분실한 경우에는 "
        "현지 재외공관의 안내에 따라 재발급 절차를 확인합니다. "
    )
    * 3,
    "etiquette": (
        "종교시설 방문 시 안내된 복장 기준을 지킵니다. "
        "촬영 전에는 허용 여부를 확인합니다. "
        "현지 주민의 사생활을 존중합니다. "
    )
    * 3,
}


# 검색 질문
QUESTIONS = [
    "막차를 어떻게 확인하나요?",
    "여권을 잃어버리면 어디에 연락하나요?",
    "종교시설 촬영할 때 무엇을 확인하나요?",
]


def main():

    # 임베딩 모델 불러오기
    model = SentenceTransformer(MODEL)

    # ChromaDB 영속 저장 경로 설정
    client = chromadb.PersistentClient(path=str(ROOT / "chroma_travel"))

    name = "travel_knowledge"

    # 기존 컬렉션 삭제
    try:
        client.delete_collection(name)

    except Exception as e:
        if "does not exist" not in str(e).lower() and "not found" not in str(e).lower():
            raise

    # 컬렉션 생성 및 코사인 거리 설정
    collection = client.create_collection(
        name=name, configuration={"hnsw": {"space": "cosine"}}
    )

    # 청크 ID, 출처, 청크 번호, 청크 본문
    items = []

    # 문서별 청크 분할
    for source, body in TRAVEL.items():
        for no, chunk in enumerate(split_text(body), 1):
            # 청크 고유 ID 생성
            chunk_id = hashlib.sha256(f"{source}-{no}".encode()).hexdigest()[:16]

            items.append((chunk_id, source, no, chunk))

    # 임베딩할 청크 본문만 추출
    texts = [item[3] for item in items]

    # 문서 임베딩 및 정규화
    vectors = model.encode(texts, normalize_embeddings=True)

    # ChromaDB에 데이터 저장
    collection.upsert(
        ids=[item[0] for item in items],
        documents=texts,
        metadatas=[{"source": x[1], "chunk_no": x[2]} for x in items],
        embeddings=vectors.astype("float32").tolist(),
    )

    # 저장된 청크 수 확인
    pp(f"저장된 청크 수: {collection.count()}개")

    # 질문별 유사도 검색
    for question in QUESTIONS:
        pp("=" * 60)
        pp(f"질문: {question}")

        # 질문 임베딩
        q_vec = model.encode([question], normalize_embeddings=True)[0]

        # 유사도가 높은 청크 3개 검색
        result = collection.query(
            query_embeddings=[q_vec.astype("float32").tolist()],
            n_results=3,
            include=["documents", "metadatas", "distances"],
        )

        # 검색 결과 추출
        documents = result["documents"][0]
        metadatas = result["metadatas"][0]
        distances = result["distances"][0]

        # 검색 결과 출력
        for rank, (doc, meta, distance) in enumerate(
            zip(documents, metadatas, distances), 1
        ):
            pp("-" * 60)
            pp(f"검색 순위: {rank}위")
            pp(f"문서명: {meta['source']}")
            pp(f"청크 번호: {meta['chunk_no']}")
            pp(f"거리: {distance:.4f}")
            pp(f"내용: {doc}")

        # 질문별 첫 번째 검색 결과 확인
        pp("-" * 60)
        pp(f"첫 번째 검색 결과: {metadatas[0]['source']}")
        pp(f"첫 번째 청크 번호: {metadatas[0]['chunk_no']}")

    pp("=" * 60)
    pp("여행지 안전 안내 지식베이스 검색 완료")


if __name__ == "__main__":
    main()
