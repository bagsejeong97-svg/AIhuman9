# day75_basic.py
# 주제: 공공 도서관 이용 규정 청크 분할 점검

import hashlib

from util.print_util import pp

# 도서관 규정 문서
LIBRARY_DOCS = {
    "회원가입": (
        "도서관 회원가입에는 본인 확인이 필요합니다. "
        "가입 후 모바일 회원증을 발급받을 수 있습니다. "
        "주소와 연락처가 변경되면 내 정보에서 수정합니다. "
    )
    * 3,
    "도서대출": (
        "일반 도서는 한 사람당 5권까지 14일간 빌릴 수 있습니다. "
        "예약자가 없는 도서는 1회에 한해 연장할 수 있습니다. "
    )
    * 3,
    "연체규정": (
        "반납 기한을 넘긴 경우 연체 일수만큼 대출이 제한됩니다. "
        "분실 도서는 동종 도서로 변상하거나 지정 절차를 따릅니다. "
    )
    * 3,
}


# 청크 분할 함수
def split_chunks(text, size, overlap):

    # 분할 조건 검사
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("청크 사이즈와 오버랩 크기를 확인")

    # 중복 공백 제거
    text = " ".join(text.split())

    # 빈 문서 처리
    if not text:
        return []

    # 청크 이동 간격 계산
    step = size - overlap

    # 문서 청크 분할
    return [text[i : i + size] for i in range(0, len(text), step)]


def main():

    # 조건별 결과 저장
    results = {}

    # 청크 분할 조건
    for size, overlap in [(80, 10), (120, 20)]:
        pp(f"조건: size={size}, overlap={overlap}")

        total = 0

        pp("청크 ID      | 원본 주제 | 순번 | 길이")
        pp("-" * 45)

        # 문서별 청크 분할
        for source, content in LIBRARY_DOCS.items():
            parts = split_chunks(content, size, overlap)
            total += len(parts)

            for index, part in enumerate(parts, 1):
                # 청크 고유 ID 생성
                key = f"{source}|{size}|{overlap}|{index}"

                chunk_id = hashlib.sha1(key.encode()).hexdigest()[:12]

                # 청크 정보 출력
                pp(f"{chunk_id} | {source} | {index} | {len(part)}자")

            pp(f"{source} 청크 수: {len(parts)}개")

        pp(f"전체 청크 수: {total}개")

        results[(size, overlap)] = total

    # 조건별 청크 수 비교
    pp("===== 청크 분할 결과 비교 =====")

    pp(f"80자/10자: {results[(80, 10)]}개")
    pp(f"120자/20자: {results[(120, 20)]}개")

    diff = results[(80, 10)] - results[(120, 20)]

    pp(f"청크 수 차이: {diff}개")

    # 결과 분석
    pp("짧은 청크는 세부 조건을 찾기 쉽지만 문맥이 끊길 수 있습니다.")
    pp("긴 청크는 문맥 유지에 유리하지만 불필요한 정보가 포함될 수 있습니다.")


if __name__ == "__main__":
    main()
