# day74_vector_graph.py
# 벡터 그래프 시각화


import matplotlib.pyplot as plt
import numpy as np

from util.print_util import pp

# 비교할 두 개의 벡터 정의
a = np.array([1, 2])
b = np.array([2, 3])
c = np.array([3, 0])

plt.figure(figsize=(7, 7))

plt.quiver(
    0,  # 시작 X좌표
    0,  # 시작 Y좌표
    a[0],  # u (벡터의 X축 이동량)
    a[1],  # v (벡터의 Y축 이동량)
    angles="xy",  # 벡터의 방향을 xy좌료계에 맞춤
    scale_units="xy",  # 벡터의 길이를 xy좌표계에 맞춤
    scale=1,  # 벡터의 길이 비율
    color="blue",  # 선 색상
    label="Vector A",  # 범례 라벨
)

plt.quiver(
    0,  # 시작 X좌표
    0,  # 시작 Y좌표
    b[0],  # u (벡터의 X축 이동량)
    b[1],  # v (벡터의 Y축 이동량)
    angles="xy",  # 벡터의 방향을 xy좌료계에 맞춤
    scale_units="xy",  # 벡터의 길이를 xy좌표계에 맞춤
    scale=1,  # 벡터의 길이 비율
    color="red",  # 선 색상
    label="Vector B",  # 범례 라벨
)

plt.quiver(
    0,  # 시작 X좌표
    0,  # 시작 Y좌표
    c[0],  # u (벡터의 X축 이동량)
    c[1],  # v (벡터의 Y축 이동량)
    angles="xy",  # 벡터의 방향을 xy좌료계에 맞춤
    scale_units="xy",  # 벡터의 길이를 xy좌표계에 맞춤
    scale=1,  # 벡터의 길이 비율
    color="green",  # 선 색상
    label="Vector C",  # 범례 라벨
)

# 좌표축 범위 설정
plt.xlim(-1, 4)
plt.ylim(-1, 4)

plt.axis("equal")  # x축과 y축의 비율을 동일하게 설정

plt.title("Vector Similarity")
plt.xlabel("Dimension 1")
plt.ylabel("Dimension 2")
plt.legend()
plt.grid()
plt.show()


# 벡터 간의 코사인 유사도 계산
def cosine_similarity(vec1, vec2):
    dot_product = np.dot(vec1, vec2)  # 내적 계산
    norm_vec1 = np.linalg.norm(vec1)  # 벡터 1의 크기 계산
    norm_vec2 = np.linalg.norm(vec2)  # 벡터 2의 크기 계산
    similarity = dot_product / (norm_vec1 * norm_vec2)  # 코사인 유사도 계산
    return similarity


# 벡터 A와 B의 코사인 유사도 계산
similarity_ab = cosine_similarity(a, b)
pp(f"코사인유사도(A,B): {similarity_ab:.4f}")

# 벡터 A와 C의 코사인 유사도 계산
similarity_ac = cosine_similarity(a, c)
pp(f"코사인유사도(A,C): {similarity_ac:.4f}")

# 벡터 B와 C의 코사인 유사도 계산
similarity_bc = cosine_similarity(b, c)
pp(f"코사인유사도(B,C): {similarity_bc:.4f}")
