# day79_langchainconcept.py
# LangChain 개념 : 함수 연결, RunnableLanbda, invoke, LLM체인

# 설치 :  python -m pip install langchain_core langchain_openai

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_openai import ChatOpenAI
from openai import OpenAI

from util.print_util import pp

MODEL_NAME = "gpt-4.1-mini"
QUESTION = "  LangGhain은 왜 사용 하나요?  "


def section(title):
    pp(f"\n{'=' * 16} {title} {'=' * 16}")


def clean_text(text):
    return text.strip()


def add_ten(value):
    return value + 10


def multiply_two(value):
    return value * 2


def make_question_dict(text):
    return {"question": text}


# 교체 가능한 프롬프트 구성요소를 생성하는 함수
def create_prompt():
    return ChatPromptTemplate.from_messages(
        [
            ("system", "AI 개념을 한국어로 두 문장 이내로 설명하세요."),
            ("human", "{question}"),
        ]
    )


# 일반적인 파이썬 함수들을 순서대로 실행하는 함수
def run_python_example():
    section("1. 일반 Python 한수 연결")
    number = 5
    pp(f"입력: {number}")
    number = add_ten(number)
    pp(f"10 더하기 : {number}")
    number = multiply_two(number)
    pp(f"2배 계산 : {number}")


# RunnableLambda를 사용해 함수를 순서대로 실행하는 함수
def run_runnable_example():
    section("2. RunnableLambda + invoke()")
    # 1) 일반 함수
    step1 = RunnableLambda(add_ten)  # 첫번째 실행할 함수 > 실행가능 함수 객체
    step2 = RunnableLambda(multiply_two)  # 두번째 실행할 함수 > 실행가능 함수 객체
    chain = step1 | step2  # 각 스텝의 실행 결과를 다음 스텝의 입력으로 하는 체인
    pp(f"입력: 5 / 체인 실행 결과 : {chain.invoke(5)}")
    # 2) 람다 함수 사용
    lambda_chain = RunnableLambda(lambda x: x + 10) | RunnableLambda(lambda x: x * 2)
    pp(f"lambda함수로 구성한 체인 실행 결과: {lambda_chain.invoke(5)}")


# OPENAI SDK 사용 함수
def run_openai_sdk_example(client):
    section("3. 일반 Python + OpenAI API")
    question = clean_text(QUESTION)
    pp(f"정리된 질문: {question}")
    response = client.responses.create(
        model=MODEL_NAME,
        instructions="AI 개념을 한국어로 두 문장 이내로 설명하세요.",
        input=question,
    )
    answer = response.output_text
    pp(f"OpenAI SDK 응답: {answer}")


# LangChain 사용 함수
def run_langchain_example():
    section("4. LangChain + 실제 OpenAI API")
    cleaner = RunnableLambda(clean_text)  # 전처리 함수를 Runnable로 변환
    mapper = RunnableLambda(make_question_dict)  # 프롬프트 입력 형식 변환
    prompt = create_prompt()
    model = ChatOpenAI(model=MODEL_NAME)
    parser = StrOutputParser()
    chain = cleaner | mapper | prompt | model | parser
    pp("체인: 전처리 > 입력 변환 > 프롬프트 > 모델 > 출력 파서")
    pp(f"입력: {QUESTION}")
    answer = chain.invoke(QUESTION)
    pp(f"LangChain 응답: {answer}")
    pp(
        "LangChain 사용의 장점은 프롬프트나 모델 객체를 교체해도 연결 구조를 재사용 가능"
    )
    pp("예:model = ChatOpenAI(model=다른모델명)")


def main():

    load_dotenv()

    run_python_example()

    run_runnable_example()

    client = OpenAI()
    try:
        run_openai_sdk_example(client)
        run_langchain_example()
    except Exception as exc:
        pp(f"API 실행 오류: {type(exc).__name__}: {exc}")
        raise


if __name__ == "__main__":
    main()
