# day82_application.py
# 주제:


import csv
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

from util.print_util import pp

BASE = Path(__file__).resolve().parent
DB_DIR = BASE / "db" / "shop_search"
OUT_DIR = BASE / "output"

MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

COLLECTION = "shop_search"
policies = [
    ("p1", "shipping", "일반 배송은 결제 후 영업일 2~3일 소요된다."),
    ("p2", "shipping", "도서산간 지역은 추가 배송비가 발생한다."),
    ("p3", "return", "단순 변심 반품은 배송 완료 후 7일 이내 접수한다."),
    ("p4", "return", "파손 상품은 사진 첨부 후 반품을 신청한다."),
    ("p5", "exchange", "사이즈 교환은 재고 확인 후 가능하다."),
    ("p6", "exchange", "교환 배송비는 사유에 따라 달라진다."),
]


cases = [
    ("반품은 며칠 안에?", "p3"),
    ("산간지역 배송 비용", "p2"),
    ("사이즈 교환 가능 여부", "p5"),
]


def build_chunk():
    rows = policies
    return [
        Document(
            page_content=content,
            metadata={"doc_id": doc_id, "policy_type": policy_type},
        )
        for doc_id, policy_type, content in rows
    ]


def get_store(embedding, docs):
    store = Chroma.from_documents(
        documents=docs,
        embedding=embedding,
        ids=[d.metadata["doc_id"] for d in docs],
        collection_name=COLLECTION,
    )

    return store


def run_experiments(store):
    eval_rows = []
    for query, expected_id in cases:
        for k in (1, 3):
            hits = store.similarity_search(query, k=k)

            identifiers = [d.metadata["doc_id"] for d in hits]

            hit = int(expected_id in identifiers)

            eval_rows.append(
                {
                    "query": query,
                    "k": k,
                    "expected_id": expected_id,
                    "retrieved_id": ",".join(identifiers),
                    "hit_at_k": hit,
                }
            )

            filtered = store.similarity_search(
                query, k=k, filter={"policy_type": "return"}
            )

            filtered_ids = [d.metadata["doc_id"] for d in filtered]
            pp("질문: ", query)
            pp("k:", k)
            pp("필터 적용 전:", identifiers)
            pp("필터 적용 후:", filtered_ids)
    return eval_rows


def write_csv(path, rows):

    path.parent.mkdir(parents=True, exist_ok=True)

    # utf-8-sig: 엑셀에서 한글이 깨지는 현상 방지
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()  # CSV 열 이름 작성
        writer.writerows(rows)  # 전체 데이터 저장

    pp("CSV 저장: ", path.name)


def main():
    docs = build_chunk()

    embedding = HuggingFaceEmbeddings(model_name=MODEL, model_kwargs={"device": "cpu"})

    store = get_store(embedding, docs)

    eval_rows = run_experiments(store)

    write_csv(OUT_DIR / "day_82_application.csv", eval_rows)


if __name__ == "__main__":
    main()
