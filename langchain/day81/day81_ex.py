
# day81_ex.py
# 주제: 문서로딩, 분할, 메타데이터, JSONL 저장

# 설치 python -m pip install langchain-core langchain-community langchain-text-splitters pypdf

import json
from collections import Counter
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from util.print_util import pp

BASE = Path(__file__).resolve().parent
DATA = BASE / 'data'
OUT = BASE / 'output' / 'chunks.jsonl'

# Document의 텍스트 길이와 원본 식별 정보를 출력하는 함수
def show_documents(documents,title):
    pp(title)
    for idx, doc in enumerate(documents, start=1):
        pp(f'[{idx}] chars={len(doc.page_content)}')
        pp('metadata:', doc.metadata) # metadata > dict
        pp('preview:', repr(doc.page_content[:105])) # repr: 문자열 표현 출력 (줄바꿈 문자 등...)

# TXT 파일 1개와 PDF 페이지들을 Document 목록으로 반환하는 함수
def load_sources():
    text_loader = TextLoader(str(DATA / '협업가이드.txt'),encoding='utf-8') # Path객체 -> 문자열로 변환
    txt_docs = text_loader.load()
    pdf_loader = PyPDFLoader(str(DATA / '협업가이드.pdf'))
    pdf_docs = pdf_loader.load()
    return txt_docs, pdf_docs

# 문서 경계와 메타데이터를 보존하며 텍스트를 분할하는 함수
def split_docs(documents, size=220, overlap=40):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size = size, # 청크 사이즈
        chunk_overlap = overlap, # 청크 오버랩
        add_start_index = True, # metadata에 청크 시작 인덱스 포함시킬지 여부
        separators=['\n\n','\n',' ',''] # 구분자 목록
    )
    return splitter.split_documents(documents)

# 청크개수, 길이 범위, 원문별 개수를 출력하는 함수
def summarize(chunks, title):
    pp(title)
    # 청크별 문자열 길이
    lengths = [len(item.page_content) for item in chunks]
    pp('chunks:',len(chunks)) # 청크 수
    # 청크 문자열 길이의 최솟값, 최댓값, 평균
    pp('length(min/max/avg):', min(lengths), max(lengths), round(sum(lengths)/len(lengths),1))
    counts = Counter(Path(d.metadata.get('source','unknown')).name for d in chunks) # 빈도수
    pp('source 별 청크 수:',dict(counts))
    for n, chunk in enumerate(chunks[:3],start=1):
        pp(f'sample{n}', repr(chunk.page_content[:100]))
        pp('metadata:',chunk.metadata)

def main():
    pp('1. Document 기본구조')

    sample = Document(
        page_content='계약서 검토가 필요합니다.',
        metadata = {'source':'example','category':'guide'}
    )

    pp('page_content:', sample.page_content)
    pp('source:', sample.metadata['source'])

    txt_docs, pdf_docs = load_sources()
    show_documents(txt_docs, '2. TXT로딩')
    show_documents(pdf_docs, '3. pdf로딩')

    pp('4. 청크 크기에 따른 비교')
    for size in [120,240]:
        for origin, docs in [('TXT',txt_docs), ('PDF',pdf_docs)]:
            chunks = split_docs(docs, size=size, overlap=30)
            summarize(chunks, f'{origin}: chunk_size={size}, overlap=30')

    pp('5. Metadata 보강 및 원문 추적')
    for doc in txt_docs + pdf_docs:
        doc.metadata['department'] = '운영지원'
        doc.metadata['doc_type'] = 'policy'
    chunks = split_docs(txt_docs + pdf_docs, size=180, overlap=30)

    for idx, chunk in enumerate(chunks, start=1):
        chunk.metadata['chunk_id'] = f'DOC-{idx:03d}' # DOC-001, DOC-002 ...

    pp('첫 청크 ID:', chunks[0].metadata['chunk_id'])
    pp('원문파일:', Path(chunks[0].metadata['source']).name)
    pp('원문문자오프셋:',chunks[0].metadata.get('start_index'))
    pp('첫 청크 전체 metadata:', chunks[0].metadata)

    pp('6. JSONL로 청크 저장')
    OUT.parent.mkdir(parents=True, exist_ok=True)

    with OUT.open('w',encoding='utf-8') as f:
        for chunk in chunks:
            f.write(json.dumps(
                {'text': chunk.page_content, 'metadata': chunk.metadata},
                ensure_ascii=False
            ) + '\n')
    pp('저장경로:', OUT)
    pp('저장건수:', len(chunks))
    

if __name__ == '__main__':
    main()
