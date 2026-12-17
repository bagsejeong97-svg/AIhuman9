# day77_ex2
# PDF 규정집 > 텍스트 추출 > 청크 분할 > 임베딩 > 벡터DB > 질문 입력
# > 유사도 검색 > 검색 문서 + 질문 > LLM 답변 > 최종 답변 + 출처

# 라이브러리 설치 : python -m pip install pymupdf

import os
import re
from pathlib import Path

import chromadb
import fitz  # pdf 텍스트 추출
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

from util.print_util import pp

BASE_DIR = Path(__file__).resolve().parent
PDF_PATH = BASE_DIR / "사내_업무규정집.pdf"
DB_PATH = BASE_DIR / "chroma_store"
COLLECTION_NAME = "company_policy_pdf"
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
TOP_K = 3


# 페이지 별로 PDF 텍스트를 추출하고 페이지 번호를 함께 저장하는 함수
def read_pdf(pdf_path):
    pages = []
    with fitz.open(pdf_path) as doc:
        for index, page in enumerate(doc, start=1):
            text = page.get_text("text", sort=True).strip()  # 읽는 순서대로 텍스트 추출
            if text:
                pages.append({"page": index, "text": text})
    return pages


# 문서를 청크로 분할하는 함수
def split_into_sections(pages):
    chunks = []
    for item in pages:
        clean = item["text"].split("실습 질문 예:")[0]
        clean = re.sub(r"AI휴먼 \| RAG 실습용 가상 규정집", "", clean)
        joined = " ".join(clean.split())
        sections = re.split(r"(?=제\d+조\s)", joined)
        for section in sections:
            if not re.match(r"제\d+조\s", section):
                continue
            match = re.match(r"(제\d+조)\s+([^\s]+)", section)
            if not match:
                continue
            chunks.append(
                {
                    "id": match.group(1),  # (제\d+조)
                    "page": item["page"],
                    "title": match.group(2),  # ([^\s]+)
                    "text": section.strip(),
                }
            )
    return chunks


# 임베딩 모델 로드 함수
def get_model():
    return SentenceTransformer(MODEL_NAME)


# chromaDB 컬렉션 생성 함수
def get_collection():
    client = chromadb.PersistentClient(path=str(DB_PATH))
    return client.get_or_create_collection(
        name=COLLECTION_NAME, configuration={"hnsw": {"space": "cosine"}}
    )


# PDF 청크를 임베딩하고 ChromaDB에 저장하는 함수
def build_index(model):
    pages = read_pdf(PDF_PATH)
    chunks = split_into_sections(pages)
    if not chunks:
        raise ValueError("PDF에서 규정 조항을 찾지 못함")
    collection = get_collection()

    texts = [item["text"] for item in chunks]

    vectors = model.encode(texts, normalize_embeddings=True).tolist()

    collection.upsert(
        ids=[item["id"] for item in chunks],
        documents=texts,
        embeddings=vectors,
        metadatas=[{"page": item["page"], "title": item["title"]} for item in chunks],
    )

    pp(f"PDF 페이지: {len(pages)}")
    pp(f"규정 청크: {len(chunks)}")

    return collection


# 질문과 의미적으로 유사한 규정을 검색하는 함수
def search(question, model, collection, top_k=TOP_K):
    vector = model.encode([question], normalize_embeddings=True).tolist()[0]

    if collection.count() == 0:
        return []

    found = collection.query(
        query_embeddings=[vector],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    results = []

    for item_id, text, meta, distance in zip(
        found["ids"][0],
        found["documents"][0],
        found["metadatas"][0],
        found["distances"][0],
    ):
        results.append(
            {
                "id": item_id,
                "text": text,
                "page": meta["page"],
                "similarity": 1.0 - float(distance),
            }
        )

    return results


# 검색 결과를 LLM에 전달할 문맥으로 구성하는 함수
def make_context(results):
    return "\n\n".join(
        f"[{item['id']} | {item['page']}페이지\n]{item['text']}" for item in results
    )


# 검색된 규정에 근거하여 LLM 답변을 생성하는 함수
def answer_with_llm(question, results):
    from openai import OpenAI

    client = OpenAI()
    prompt = (
        "너는 사내 규정 안내 담당자야.\n"
        "반드시 아래 근거 문서만 사용해서 답변해\n"
        "근거가 없다면 '규정집에서 확인할 수 없습니다'라고 답변해\n"
        "답변 끝에 [제N조, N페이지] 형식으로 출처를 표시해\n"
        "질문과 관련 없는 조항은 절대로 인용하지마\n\n"
        f"[근거문서]\n{make_context(results)}\n\n"
        f"[질문]\n{question}"
    )
    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"), input=prompt
    )
    return response.output_text.strip()


def main():
    # pp(read_pdf(PDF_PATH)) # pages
    # pp(split_into_sections(read_pdf(PDF_PATH)))  # chunks
    load_dotenv(BASE_DIR / ".env")
    if not PDF_PATH.exists():
        raise FileExistsError(f"PDF 파일이 없음: {PDF_PATH}")

    model = get_model()

    collection = build_index(model)  # PDF일ㄹ기 > 청크 > 임베딩 >DB저장

    while True:
        question = input("\n질문(종료:q):").strip()

        if question.lower() in {"q", "quit", "exit"}:
            break
        if not question:
            continue
        results = search(question, model, collection)

        pp("\n[검색 결과]")

        for item in results:
            pp(f"{item['id']} / {item['page']}페이지유사도 {item['similarity']:.3f}")

        pp("\n[답변]")
        pp(answer_with_llm(question, results))


if __name__ == "__main__":
    main()
