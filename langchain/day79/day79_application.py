# day79_application.py
# 주제:

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import AIMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_openai import ChatOpenAI
from openai import OpenAI

from util.print_util import pp

data = [
    {"book": "  해리포터", "section": "  판타지", "status": "대출가능"},
    {"book": "  이상한나라의 앨리스   ", "section": "동화   ", "status": "대출가능"},
    {"book": "", "section": "시사  ", "status": "대출 불가능  "},
]


def normalize(data):
    normalized = {
        "book": data["book"].strip(),
        "section": data["section"].strip(),
        "status": data["status"].strip(),
    }
    if not normalized["book"] or not normalized["section"] or not normalized["status"]:
        raise ValueError("입력란이 비어있습니다.")

    return normalized


def create_prompt():
    return ChatPromptTemplate.from_messages(
        [
            ("system", "너는 도서대출 서비스 담당자야."),
            ("human", "책: {book}, 종류:{section}, 상태:{status}"),
        ]
    )


def mock_model(prompt_value):
    human_message = prompt_value.to_messages()[1].content
    return AIMessage(human_message)


def run_langchain():
    nor = RunnableLambda(normalize)
    prompt = create_prompt()
    model = RunnableLambda(mock_model)
    parser = StrOutputParser()
    chain = nor | prompt | model | parser
    pp("모의 모델 test 결과")
    pp("실행 순서 : nor | prompt | model | parser")
    for item in data:
        try:
            result = chain.invoke(item)
            pp(result)
        except ValueError as exc:
            pp("오류: ", exc)


if __name__ == "__main__":
    run_langchain()
