# day79_ex.py
# 주제: LangChain : prompt > OpenAI Model > Parser > Chain

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_openai import ChatOpenAI

from util.print_util import pp


# 구분선 출력 함수
def divider(name):
    pp(f"\n{'=' * 12} {name} {'=' * 12}")


# 모델 생성 함수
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


# LangChain의 프롬프트, 모델, 파서, 체인 실습 함수
def run_demo():

    model = build_model()

    # AIMessage의 content를 일반 문자열로 변환하는 파서
    parser = StrOutputParser()

    divider("1. 구성요소 분리")

    # 시스템 메시지와 사용자 메시지로 구성된 채팅 프롬프트
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "너는 한국어 AI 기술 문서 작성 도우미야."),
            ("human", "분야: {topic}\n질문:{question}\n2문장으로 답해."),
        ]
    )

    # 프롬프트에 전달할 변수
    inputs = {"topic": "AI", "question": "실무에서 검증이 왜 중요해?"}

    prompt_value = prompt.invoke(inputs)

    # ChatPromptValue를 메시지 리스트로 변환하여 개수 확인
    pp("프롬프트 메시지 수: ", len(prompt_value.to_messages()))

    response = model.invoke(prompt_value)

    pp("모델 반환 타입: ", type(response).__name__)

    # AIMessage를 문자열로 변환
    text = parser.invoke(response)

    pp("파싱 결과: ", text)

    divider("2. LCEL 체인")

    chain = prompt | model | parser  # 체인 생성

    result = chain.invoke(inputs)  # 체인 호출(실행)

    pp("체인 결과: ", result)

    divider("3. 입력 변수 변경")

    # 질문은 고정하고 토픽을 변경해서 실행
    for topic in ("AI", "데이터 엔지니어링"):
        payload = {"topic": topic, "question": "품질을 높이는 방법은?"}
        pp(f"{topic}: {chain.invoke(payload)}")

    divider("4. PromptTemplate와 ChatPromptTemplate")

    plain = PromptTemplate.from_template("다음 개념을 한 줄로 설명하세요: {concept}")
    plain_value = plain.invoke({"concept": "LangChain"})
    pp("문자열 템플릿 결과: ", plain_value.to_string())

    pp("채팅 템플릿 결과: ", prompt_value.to_messages()[1].content)

    plain_chain = plain | model | parser

    plain_result = plain_chain.invoke({"concept": "LangChain"})

    pp("일반 프롬프트 모델 응답: ", plain_result)

    divider("5. RunnableLambda 전처리")

    def normalize(data):
        return {"topic": data["topic"].strip(), "question": data["question"].strip()}

    # normalize함수를 Runnable 객체로 감싼 후에 기존 체인에 연결
    normalized_chain = RunnableLambda(normalize) | chain

    raw_data = {
        "topic": "  AI 시스템  ",
        "question": "  유지 보수에 필요한 항목은?     ",
    }

    final = normalized_chain.invoke(raw_data)

    pp(
        {
            "model": os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            "input": raw_data,
            "normalized": normalize(raw_data),
            "answer": final,
        }
    )

    divider("6. 의도적으로 오류 확인")

    try:
        chain.invoke({"topic": "AI"})

    except KeyError as exc:
        pp("입력 변수 누락 오류: ", exc)


if __name__ == "__main__":
    run_demo()
