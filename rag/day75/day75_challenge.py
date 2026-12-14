# day75_challenge.py
# 보호센터 지침 : 정책 버젼 교체와 구버젼 청크 삭제 검증

import json
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

from util.print_util import pp, up

ROOT = Path(__file__).resolve().parent

MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

DOCUMENTS = {
    "adoption": "입양 상담은 온라인 신청 후 담당자와 일정을 조율합니다. ",
    "medical": "보호동물 진료 일정은 수의사와 담당자 협의 후 확정합니다. ",
    "visit": "보호센터 방문 예약은 5일 전에 온라인으로 접수합니다. ",
}

QUESTION = "보호센터 방문은 언제 예약해야 하나요?"


def make_chunks(source, content, version, size=85, overlap=15):
    text = " ".join((content * 3).split())
    chunks = []
    for index, start in enumerate(range(0, len(text), size - overlap), 1):
        chunks.append(
            {
                "id": f"{source}_{version}_{index}",  # 청크ID
                "source": source,  # 출처
                "version": version,  # 버젼
                "text": text[start : start + size],  # 청크 본문
                "chunk_no": index,  # 청크 번호
            }
        )
    return chunks


def insert(collection, model, chunks):
    vectors = model.encode([x["text"] for x in chunks], normalize_embeddings=True)
    collection.upsert(
        ids=[x["id"] for x in chunks],
        documents=[x["text"] for x in chunks],
        metadatas=[
            {"source": x["source"], "version": x["version"], "chunk_no": x["chunk_no"]}
            for x in chunks
        ],
        embeddings=vectors.astype("float32").tolist(),
    )


def query(collection, model, question):
    vector = model.encode([question], normalize_embeddings=True)[0]
    found = collection.query(
        query_embeddings=[vector.astype("float32").tolist()],
        n_results=min(5, collection.count()),
        include=["documents", "metadatas", "distances"],
    )
    return [
        {
            "id": doc_id,
            "source": meta["source"],
            "version": meta["version"],
            "distance": round(float(dist), 4),
            "content": text,
        }
        for doc_id, text, meta, dist in zip(
            found["ids"][0],
            found["documents"][0],
            found["metadatas"][0],
            found["distances"][0],
        )
    ]


def main():

    model = SentenceTransformer(MODEL)

    client = chromadb.PersistentClient(path=str(ROOT / "chroma_shelter"))

    name = "shelter_rules"

    try:
        client.delete_collection(name)
    except Exception as exc:
        if (
            "does not exist" not in str(exc).lower()
            and "not found" not in str(exc).lower()
        ):
            raise

    collection = client.create_collection(
        name=name, configuration={"hnsw": {"space": "cosine"}}
    )

    old = []
    for source, content in DOCUMENTS.items():
        old.extend(make_chunks(source, content, version="v1"))

    insert(collection, model, old)

    before = query(collection, model, QUESTION)

    updated = make_chunks(
        "visit", "보호센터 방문 예약은 2일 전에 온라인으로 접수합니다.", version="v2"
    )

    insert(collection, model, updated)

    mixed = query(collection, model, QUESTION)

    old_ids = [x["id"] for x in old if x["id"].startswith("visit_v1_")]

    collection.delete(ids=old_ids)

    after = query(collection, model, QUESTION)

    remaining = collection.get(ids=old_ids)["ids"]

    assert not remaining, "구버젼 방문 규정이 남아 있습니다."

    report = {
        "before": before,
        "mixed": mixed,
        "after": after,
        "deleted_ids": old_ids,
        "remaining_old_ids": remaining,
    }

    output = ROOT / "shelter_version_report.json"
    output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    pp("초기: ", [(x["source"], x["version"]) for x in before])
    pp("신/구 공존: ", [(x["source"], x["version"]) for x in mixed])
    pp("삭제 후: ", [(x["source"], x["version"]) for x in after])
    pp("검증 완료 보고서: ", output)


if __name__ == "__main__":
    main()


up(5)
