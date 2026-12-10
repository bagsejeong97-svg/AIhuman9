# 코사인 유사도(Cosine Similarity)는 두 벡터 간의 유사도를 측정하는 방법 중 하나입니다. 주로 텍스트 데이터에서 문서 간의 유사도를 계산할 때 사용됩니다. 코사인 유사도는 두 벡터 사이의 각도를 기반으로 계산되며, 값은 -1에서 1 사이의 범위를 가집니다. 값이 1에 가까울수록 두 벡터는 유사하며, 값이 -1에 가까울수록 두 벡터는 반대 방향을 가리킵니다.


import numpy as np
from util.print_util import pp

# 비교할 두 개의 벡터 정의
a = np.array([1,2])
b = np.array([2,3])

# 두 벡터의 내적 계산
dot_product = np.dot(a, b) # 1*2 + 2*3 = 2 + 6 = 8

# 두 벡터의 크기 계산
norm_a = np.linalg.norm(a) # sqrt(1^2 + 2^2) = sqrt(1 + 4) = sqrt(5) = 2.23
norm_b = np.linalg.norm(b) # sqrt(2^2 + 3^2) = sqrt(4 + 9) = sqrt(13) = 3.60

# 코사인 유사도 계산
similarity = dot_product / (norm_a * norm_b) # 8 / (2.23 * 3.60) = 0.992

# 부동소수점 계산 오찬 방지
similarity = np.clip(similarity, -1.0, 1.0) 

# 두 벡터 사이의 각도 계산 (라디안 단위)
# 각도 = arccos(코사인 유사도)
# np.degrees() : 라디언 > 도 단위로 변환
# 라디언 = 원의 반지름이 1인 원에서 호의 길이가 반지름과 같을 때의 중심각
angle = np.degrees(np.arccos(similarity)) # arccos(0.997) = 0.077 rad = 4.41도

# 유클리드 거리 계산
distance = np.linalg.norm(a - b) # sqrt((1-2)^2 + (2-3)^2) = sqrt(1 + 1) = sqrt(2) = 1.414...

# 결과 출력
pp(f"벡터 a: {a}")
pp(f"벡터 b: {b}")
pp(f"내적: {dot_product}")
pp(f"벡터 a의 크기: {norm_a}")
pp(f"벡터 b의 크기: {norm_b}")
pp(f"코사인 유사도: {similarity:.4f}")
pp(f"두 벡터 사이의 각도(도 단위): {angle:.2f}도")
pp(f"유클리드 거리: {distance:.4f}")







































