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

data = [{"plant": "무궁화", "location": "안방"}, {"plant": "벚꽃", "location": "거실"}]


def create_prompt():
    return ChatPromptTemplate.from_messages(
        [
            ("system", "실내 식물의 관리 방법을 안내하세요."),
            ("human", "식물: {plant}, 위치: {location}"),
        ]
    )


def mock_model(prompt_value):
    return AIMessage(content="식물에 물과 햇빛을 공급해주세요.")


def run_langchain_example():
    prompt = create_prompt()
    model = RunnableLambda(mock_model)
    parser = StrOutputParser()
    chain = prompt | model | parser

    pp("모의 모델 응답입니다.")
    for item in data:
        pp(item)
        result = chain.invoke(item)
        if isinstance(result, str):
            pp("문자열 확인: True")
            pp(result)


if __name__ == "__main__":
    run_langchain_example()
