# day81_basic.py
# 카페 메뉴 문서의 분할 구조 확인

from pathlib import Path

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from util.print_util import pp, up

BASE = Path(__file__).resolve().parent

# 텍스트 파일을 읽는 TextLoader
loader = TextLoader(str(BASE / "data" / "카페메뉴.txt"), encoding="utf-8")

# 텍스트 파일을 읽어서 문서리스트 생성
docs = loader.load()

pp("카페 문서 정보")
pp("문서 수: ", len(docs))

for doc in docs:
    doc.metadata.update({"category": "menu", "store": "푸른잔"})  # 메타데이터 추가
    pp("원본 글자 수: ", len(doc.page_content))

# 문서를 분할해서 청크들을 생성하는 텍스트스플리터
splitter = RecursiveCharacterTextSplitter(
    chunk_size=100,  # 청크 최대 길이 (문자 수)
    chunk_overlap=20,  # 문맥 보존을 위한 청크간 최대 중복 길이 (문자 수)
    add_start_index=True,  # 각 청크의 메타데이터에 원문 시작 위치 정보 추가
)

chunks = splitter.split_documents(docs)  # 문서를 분할해서 청크들 생성

for idx, chunk in enumerate(chunks, start=1):
    pp(f"청크 {idx}, 길이 = {len(chunk.page_content)}")
    pp(repr(chunk.page_content[:70]), chunk.metadata)

up(5)
