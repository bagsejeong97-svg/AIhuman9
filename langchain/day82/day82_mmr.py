# day82_mmr.py# day82_mmr.py
# 일반 유사도 검색과 MMR 검색의 차이 비교

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

from util.print_util import pp, up

MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
QUESTION = "장학금 신청 방법과 자격 조건, 지급 시기를 알려줘"


def show_results(title, docs):
    """검색된 문서의 순서, ID, 내용을 출력합니다."""
    pp(f"\n[{title}]")
    for rank, doc in enumerate(docs, 1):
        pp(f"{rank}. {doc.metadata['id']}: {doc.page_content}")


def main():
    # 유사한 신청 안내 3개와 서로 다른 장학금 정보 3개
    rows = [
        ("A", "장학금은 학교 포털에서 온라인으로 신청합니다."),
        ("B", "장학금 신청은 대학 포털에서 진행합니다."),
        ("C", "장학금 신청서는 학교 포털에서 제출합니다."),
        ("D", "성적 장학금은 직전 학기 평점 3.5 이상이어야 합니다."),
        ("E", "장학금은 학기 종료 후 지급됩니다."),
        ("F", "소득 기준에 따라 생활비 장학금 자격이 결정됩니다."),
    ]
    docs = [
        Document(page_content=content, metadata={"id": ident})
        for ident, content in rows
    ]
    embedding = HuggingFaceEmbeddings(
        model_name=MODEL,  # 한국어를 지원하는 문장 임베딩 모델
        model_kwargs={"device": "cpu"},  # CPU에서 실행
    )
    # persist_directory를 생략하여 실행할 때마다 임시 DB 생성
    store = Chroma.from_documents(
        documents=docs,  # 검색할 문서 목록
        embedding=embedding,  # 문서와 질문을 벡터로 변환
        collection_name="day82_mmr_demo",  # 임시 컬렉션 이름
    )
    pp("질문:", QUESTION)
    pp("\n[전체 문서]")
    for doc in docs:
        pp(doc.metadata["id"], doc.page_content)

    # 질문과 유사한 순서대로 상위 3개를 반환
    similar = store.similarity_search(QUESTION, k=3)
    show_results("일반 유사도 검색 (k=3)", similar)

    for weight in (0.2, 0.5, 0.8):
        # MMR: 질문 관련성과 이미 선택한 문서와의 중복을 함께 고려
        retriever = store.as_retriever(
            search_type="mmr",  # Maximal Marginal Relevance
            search_kwargs={
                "k": 3,  # 최종 반환할 문서 3개
                "fetch_k": 6,  # MMR이 비교할 후보 문서 6개
                "lambda_mult": weight,  # 낮을수록 다양성 강조
            },
        )
        selected = retriever.invoke(QUESTION)  # MMR 검색 실행
        show_results(f"MMR 검색 (lambda_mult={weight})", selected)

    pp("\n해석: 일반 검색은 질문과의 유사도를 우선합니다.")
    pp("MMR은 관련성뿐 아니라 결과 사이의 중복도 고려합니다.")
    pp("실제 선택 순서는 임베딩 모델과 질문에 따라 달라집니다.")


if __name__ == "__main__":
    main()
    up(5)
