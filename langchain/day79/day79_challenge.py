# day79_challenge.py
# 주제:
import argparse
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import AIMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_openai import ChatOpenAI

from util.print_util import pp

data = [
    {"role": "  소방관", "skill": "용기  ", "difficulty": "  실무"},
    {"role": "학생   ", "skill": "성실함   ", "difficulty": "  기초"},
    {"role": "  군인", "skill": "  희생정신", "difficulty": "심화   "},
    {"role": "백수   ", "skill": "    돈", "difficulty": "   매우매우매우 어려움  "},
]

allowed = ("기초", "실무", "심화")


def normalized(data):
    normalize = {
        "role": data["role"].strip(),
        "skill": data["skill"].strip(),
        "difficulty": data["difficulty"].strip(),
    }
    if not normalize["role"] or not normalize["skill"] or not normalize["difficulty"]:
        raise ValueError("입력 값이 비어있습니다.")
    elif normalize["difficulty"] not in allowed:
        raise ValueError("허용되지 않은 난이도 입니다.")

    return normalize


MODEL_NAME = "gpt-4.1-mini"


def create_prompt():
    return ChatPromptTemplate.from_messages(
        [
            ("system", "너는 면접 주제멸 질문 가이드야"),
            ("human", "직업:{role},기술:{skill},난이도:{difficulty}"),
        ]
    )


def build_model():
    load_dotenv()
    model_name = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    model = ChatOpenAI(
        model=model_name,  # 모델명
        temperature=0,  # 응답의 무작위성 최소화
        max_retries=2,  # API 호출 실패시 재시도 횟수
        timeout=30,  # API 요청 후 응답까지 제한 시간 (초)
    )
    pp("사용 모델: ", model_name)
    return model


def build_guide_chain(model):
    load_dotenv()
    nor = RunnableLambda(normalized)
    prompt = create_prompt()
    parser = StrOutputParser()
    chain = nor | prompt | model | parser
    return chain


def mock_model(prompt_value):
    human_message = prompt_value.to_messages()[1].content
    return AIMessage(human_message)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true")
    args = parser.parse_args()

    if args.real:
        pp("실제 모델 실행: API 키 필요 및 비용 발생 가능")
        model = build_model()
    else:
        pp("모의 모델 실행")
        model = RunnableLambda(mock_model)

    chain = build_guide_chain(model)

    for item in data:
        try:
            result = chain.invoke(item)
            pp(result)
        except ValueError as e:
            pp("오류 : ", e)


if __name__ == "__main__":
    main()
