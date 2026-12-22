# day80_application.py
# 주제:
import json
import re

from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableLambda
from pydantic import BaseModel, Field

from util.print_util import pp


class CompanySchema(BaseModel):
    intent: str = Field(min_length=1, description="배송/환불/기타")
    urgent: bool = Field(description="긴급 여부")
    route: str = Field(min_length=1, description="담당 팀")


comapny_parser = JsonOutputParser(pydantic_object=CompanySchema)


company_perompt = PromptTemplate.from_template(
    "고객문의의 의도.긴급여부,담당팀을 분류하시오.\n"
    "{format_instructions}\n"
    "<본문>{text}</본문>\nJSON만 출력하세요"
).partial(format_instructions=comapny_parser.get_format_instructions())


def mock_company(prompt_value):
    message = prompt_value.to_string()  # PromptValue > 문자열
    match = re.search(r"<본문>(.*?)</본문>", message, re.DOTALL)
    text = match.group(1).strip() if match else ""
    if "배송" in text:
        intent = "배송"
    elif "환불" in text:
        intent = "환불"
    else:
        intent = "기타"

    # 문의에 (오늘,긴급) 단어 사용시 urgent : True르 반환
    sud = ["오늘", "긴급"]
    urgent = any(s in text for s in sud)

    if intent == "배송":
        route = "배송팀"
    elif intent == "환불":
        route = "환불팀"
    else:
        route = "담당확인"

    return json.dumps({"intent": intent, "urgent": urgent, "route": route})


def validate_comapny(value):
    result = CompanySchema.model_validate(value).model_dump()
    if result["intent"] not in {"배송", "환불", "기타"}:
        raise ValueError("intent 확인요망")
    if result["urgent"] not in [True, False]:
        raise ValueError("urgent 확인요망")

    # route_map = {
    #     "배송": "배송팀",
    #     "환불": "환불팀",
    #     "기타": "담당확인",
    # }
    # if result["route"] != route_map[result["intent"]]:
    #     raise ValueError("담당팀 매핑 오류")
    if (
        (result["intent"] == "배송" and result["route"] != "배송팀")
        or (result["intent"] == "환불" and result["route"] != "환불팀")
        or (result["intent"] == "기타" and result["route"] != "담당확인")
    ):
        raise ValueError("담당팀 매핑 오류")
    return result


def main():
    texts = [
        "오늘 환불이 필요합니다.",
        "긴급하게 배송이 필요합니다.",
        "기타 확인이 필요합니다",
        "오늘 몇시에 도착하나요",
    ]

    chain = (
        company_perompt
        | RunnableLambda(mock_company)
        | comapny_parser
        | RunnableLambda(validate_comapny)
    )

    examples = chain.batch([{"text": t} for t in texts])
    for text, result in zip(texts, examples):
        pp(text)
        pp(result)


if __name__ == "__main__":
    main()
