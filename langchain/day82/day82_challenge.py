# day82_challenge.py
# 주제:
import json
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

from util.print_util import pp

BASE = Path(__file__).resolve().parent
DB_DIR = BASE / "db" / "recruitment_search"
OUT_DIR = BASE / "output"

# 임베딩 모델명
MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

COLLECTION = "recruitment_search"  # Chroma 컬렉션 이름

items = [
    ("a", "넥스트데이터", "데이터 분석", "yes", "Python SQL 통계 대시보드"),
    ("b", "바이트랩", "데이터 엔지니어", "no", "Python ETL 데이터 파이프라인"),
    ("c", "클라우드팜", "백엔드", "yes", "FastAPI Python PostgreSQL"),
    ("d", "리서치웍스", "데이터 과학", "yes", "Python 머신러닝 모델 평가"),
    ("e", "비전AI", "컴퓨터비전", "no", "PyTorch 영상 분류"),
    ("f", "모델로직", "ML 엔지니어", "yes", "Python MLOps 모델 서빙"),
    ("g", "코드메이트", "프론트엔드", "no", "JavaScript React UI"),
    ("h", "인사이트닷", "BI 분석", "no", "SQL 지표 설계 시각화"),
]


def build_chunks():
    rows = items
    return [
        Document(
            page_content=content,
            metadata={
                "doc_id": doc_id,
                "company": company,
                "job_role": job_role,
                "remote": remote,
            },
        )
        for doc_id, company, job_role, remote, content in rows
    ]


def get_store(embedding, docs):

    DB_DIR.mkdir(parents=True, exist_ok=True)
    marker = DB_DIR / ".indexed"
    if not marker.exists():
        store = Chroma.from_documents(
            documents=docs,
            embedding=embedding,
            ids=[d.metadata["doc_id"] for d in docs],
            collection_name=COLLECTION,
            persist_directory=str(DB_DIR),
        )
        marker.write_text(MODEL, encoding="utf-8")

    else:
        if marker.read_text(encoding="utf-8") != MODEL:
            raise RuntimeError("임베딩 모델이 다름 새컬렉션 구성 필요")

        store = Chroma(
            collection_name=COLLECTION,
            persist_directory=str(DB_DIR),
            embedding_function=embedding,
        )
    return store


def run_experiments(store):

    question = "Python 데이터 분석"

    s_retriever = store.as_retriever(search_type="similarity", search_kwargs={"k": 3})

    m_retriever = store.as_retriever(
        search_type="mmr", search_kwargs={"k": 3, "fetch_k": 6, "lambda_mult": 0.5}
    )

    filtered = store.similarity_search(question, k=3, filter={"remote": "yes"})
    s_retrieved = s_retriever.invoke(question)

    m_retrieved = m_retriever.invoke(question)

    pp("similarity")
    for doc in s_retrieved:
        pp(doc.metadata["company"], doc.metadata["job_role"])
    pp("mmr")
    for doc in m_retrieved:
        pp(doc.metadata["company"], doc.metadata["job_role"])
    pp("filter")
    for doc in filtered:
        pp(doc.metadata["company"], doc.metadata["job_role"])

    results = {
        "question": question,
        "similarity": [doc.metadata for doc in s_retrieved],
        "mmr": [doc.metadata for doc in m_retrieved],
        "remote_filtered": [doc.metadata for doc in filtered],
    }

    return results


def write_json(path, results):
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=4)


def main():
    docs = build_chunks()

    embedding = HuggingFaceEmbeddings(model_name=MODEL, model_kwargs={"device": "cpu"})

    store = get_store(embedding, docs)

    results = run_experiments(store)

    write_json(OUT_DIR / "day82_challenge.json", results)
    report = """
    MMR은 질문과의 관련성뿐만 아니라
    문서 간의 다양성을 함께 고려하여 문서를 반환한다.

    그러나 Similarity의 검색 결과가 이미 다양하다면
    MMR에서도 같은 결과가 반환될 수 있다.

    결과적으로 MMR이 항상 Similarity와 다른 결과를
    반환하는 것은 아니다.

    이번 결과에서는 상위 1위와 2위는 동일했지만,
    3위는 다른 결과를 반환했다.
    """

    (OUT_DIR / "day82_challenge_report.txt").write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
