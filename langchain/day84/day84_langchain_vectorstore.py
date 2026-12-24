# day84_langchain_vectorstore.py
# LangChain을 사용한 벡터 저장소

import os

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore  # 메모리에 벡터 스토어 생성
from langchain_openai import OpenAIEmbeddings  # Open Ai 임베딩

from util.print_util import pp

load_dotenv()

# 임베딩 모델 생성
embeddings = OpenAIEmbeddings(
    model=os.getenv("OPENAI_EMBEDDINGS_MODEL", "text-embedding-3-small")
)

# 회사 규정 문서 생성
documents = [
    Document(
        page_content="신입사원의 수습 기간을 3개월입니다.",
        metadata={"source": "인사규정.txt"},
    ),
    Document(
        page_content="점심시간은 12시부터 13시까지입니다.",
        metadata={"source": "근무규정.txt"},
    ),
    Document(
        page_content="출장비는 영수증 제출 후 정산합니다.",
        metadata={"source": "출장규정.txt"},
    ),
    Document(
        page_content="재택근무는 부서장의 승인이 필요합니다.",
        metadata={"source": "근무규정.txt"},
    ),
]

# 메모리 기반 벡터 저장소 생성
vector_store = InMemoryVectorStore(embedding=embeddings)

# 벡터 저장소에 문서 추가
vector_store.add_documents(documents=documents)

# 사용자 질문
query = "신입 직원 수습 기간은 얼마인가요?"

# 유사도 점수와 상위 2개 문서 검색
results = vector_store.similarity_search_with_score(query, k=2)

pp("[유사도 검색]")

for document, score in results:
    pp("본문: ", document.page_content)
    pp("출처: ", document.metadata["source"])
    pp(f"점수: {score:.4f}")

# 벡터 저장소를 Retiever로 변환
retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 2})

# 검색된 Document
retrieved_documents = retriever.invoke(query)

pp("[Retriever 검색]")

for document in retrieved_documents:
    pp(document.page_content)
