# [튜터의 따뜻한 응원 한마디 🌱]
# 처음이어도 괜찮아요! 차근차근 코드를 채워 멋진 결과물을 확인해 봐요.
# 1) 간식 개수와 간식 이름 목록을 읽어요.
n = int(input())
items = input()
# 2) 확인할 위치와 반복 횟수를 읽어요.
index = int(input())
repeat_count = int(input())
# 3) 선택한 항목, 연결 목록, 반복 목록, 개수를 준비해요.

result = None
joined = []
repeated = []
length = 0
item_list = list(items.split(" "))

if index > len(item_list) - 1:
    result = "없음"
else:
    result = item_list[index]

joined = item_list + item_list

for i in range(repeat_count):
    repeated += joined

length = len(item_list)


# TODO: 위치가 유효한지 살펴보고, 목록 연산 결과와 개수를 구해요.
# 4) 안내 문구와 결과를 출력해요.
print("선택한 항목:", result)
print("두 번 연결:", joined)
print("반복 결과:", repeated)
print("원소 수:", length)
