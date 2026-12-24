# day84_langchain_agent.py
# langchain을 사용한 Agent

import os

from dotenv import load_dotenv
from langchain.agents import create_agent  # Agent 생성
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

from util.print_util import pp

load_dotenv()

# 채팅 모델
model = ChatOpenAI(model=os.getenv("OPENAI_CHAT_MODEL", "gpt-4.1-mini"))


# 총 매출을 계산하는 Tool
@tool
def calculate_sales(price: int, quantity: int) -> int:
    """상품의 단가와 판매 수량읍 곱해서 총매출을 계산"""
    return price * quantity  # 단가 * 수량


# 회사 규정 검색 기능 Tool
@tool
def search_company_rule(topic: str) -> str:
    """수습 기간 , 점심 시간, 재택 근문 관련된 회사 규정을 검색"""
    rules = {
        "수습": "신입사원의 수습 기간은 3개월입니다.",
        "점심": "점심시간은 12시 부터 13시 입니다.",
        "재택": "재택근무는 부서장의 승인이 필요합니다.",
    }
    for keyword, rule in rules.items():
        if keyword in topic:
            return rule
    return "관련 규정을 찾을 수 없음"


# 모델과 Tool을 연결해서 Agent 생성
agent = create_agent(
    model=model,
    tools=[calculate_sales, search_company_rule],
    system_prompt=(  # Agent의 역할과 행동 지침 설명
        "당신은 회사 업무 지원 AI입니다.필요한 경우 제공한 도구를 사용하세요."
    ),
)


# Agent 실행
result = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": (
                    "단가 15000원인 상품을 30개 판매했을 때"
                    "총 매출과 회사의 점심시간을 알려줘."
                ),
            }
        ]
    }
)

# Agent의 전체 메세지 처리 과정 확인
for message in result["messages"]:
    pp("메세지 타입: ", message.type)
    pp(message)

# 최종 응답 출력
pp("\n[최종 응답]")
pp(result["messages"][-1].content)
