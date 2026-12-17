# day79_challenge.py
# 주제:
import argparse
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import AIMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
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


def create_prompt():
    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """너는 6세 이하 어린이 면접 질문 가이드야.
        면접 질문을 3개 작성하세요.
        각 질문마다 모범 답변을 포함하세요.

        주어진 난이도에 맞게 질문을 작성하세요.
        - 기초: 기본 개념과 이해도를 확인하는 질문
        - 실무: 실제 경험과 상황 대처에 관한 질문
        - 심화: 문제 해결 능력과 판단력을 확인하는 질문

        어려운 전문 용어는 최소화하고 쉽게 이해할 수 있도록 설명하세요.
        모범 답변은 면접에서 직접 말할 수 있도록 자연스럽게 작성하세요.
        전체 응답은 500자 이내로 작성하세요.""",
            ),
            (
                "human",
                "직업: {role}, 기술: {skill}, 난이도: {difficulty}",
            ),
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

# 터미널 실행
# 실제 모델 사용시 python langchain/day79/day79_challenge.py --real
# 모의 모델 사용시  python langchain/day79/day79_challenge.py
