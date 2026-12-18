# day80_basic.py
# 주제:
import json
import os
import re

from dotenv import load_dotenv
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from pydantic import BaseModel, Field, ValidationError

from util.print_util import pp, up


class JobSchema(BaseModel):
    company: str = Field(min_length=1, description="회사명")
    role: str = Field(min_length=1, description="직무")
    remote: bool = Field(description="재택근무 가능 여부")


summary_parser = JsonOutputParser(pydantic_object=JobSchema)

summary_prompt = PromptTemplate.from_template(
    "채용 공고를 추출하시오.\n"
    "{format_instructions}\n"
    "<본문>{text}</본문>\nJSON만 출력하세요."
).partial(format_instructions=summary_parser.get_format_instructions())


def mock_summary(prompt_value):
    message = prompt_value.to_string()  # PromptValue > 문자열
    match = re.search(r"<본문>(.*?)</본문>", message, re.DOTALL)
    text = match.group(1).strip() if match else ""
    parts = text.split("/")
    company = parts[0].strip()
    role = parts[1].strip()
    remote = parts[2].strip()
    if remote == "재택 가능":
        remote = True
    else:
        remote = False
    return json.dumps({"company": company, "role": role, "remote": remote})


def validate_summary(value):
    return JobSchema.model_validate(value).model_dump()


def main():

    pp("단일 체인 invoke")
    job_chain = (
        summary_prompt
        | RunnableLambda(mock_summary)
        | summary_parser
        | RunnableLambda(validate_summary)
    )
    example = "세모테크 / 데이터 분석가 / 재택 가능"

    result = job_chain.invoke({"text": example})

    pp(result)

    pp("일괄 실행 batch")
    texts = [
        example,
        "유니셈 / 품질 보증 관리사 / 재택 불가능",
    ]
    results = job_chain.batch([{"text": t} for t in texts])
    for item in results:
        pp(item)


if __name__ == "__main__":
    main()
