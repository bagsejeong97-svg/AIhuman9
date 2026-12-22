# day82_basic.py
# 주제:

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

from util.print_util import pp

# 임베딩 모델명
MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

COLLECTION = "festival_search"  # Chroma 컬렉션 이름


def build_chunks():
    records = [
        ("서울재즈", "서울", "음악", "야외 재즈 공연과 밴드 무대"),
        ("한강페스타", "서울", "체험", "한강에서 즐기는 야외 체험과 전시"),
        ("부산록", "부산", "음악", "해변에서 열리는 록 음악 공연"),
        ("제주푸드", "제주", "음식", "제주 향토 음식 시식 행사"),
        ("대전영화", "대전", "영화", "독립영화 상영과 감독 대화"),
    ]
    return [
        Document(
            page_content=content,
            metadata={"festival_name": festival_name, "region": region, "genre": genre},
        )
        for festival_name, region, genre, content in records
    ]


def get_store(embedding, docs):
    store = Chroma.from_documents(
        documents=docs,
        embedding=embedding,
        ids=[d.metadata["festival_name"] for d in docs],
        collection_name=COLLECTION,
    )

    return store


def run_experiments(store):
    question = "야외 음악 공연"
    query = question

    hits = store.similarity_search(query, k=2)
    filtered = store.similarity_search(query, k=2, filter={"region": "서울"})

    pp("상위2개")
    for doc in hits:
        pp(doc.metadata["festival_name"])
    pp("필터후 상위 2개")
    for doc in filtered:
        pp(doc.metadata["festival_name"])


def main():
    docs = build_chunks()
    embedding = HuggingFaceEmbeddings(model_name=MODEL, model_kwargs={"device": "cpu"})
    store = get_store(embedding, docs)

    run_experiments(store)


if __name__ == "__main__":
    main()
