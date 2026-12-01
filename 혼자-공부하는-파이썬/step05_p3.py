# [튜터의 따뜻한 응원 한마디 🌱]
# 처음이어도 괜찮아요! 차근차근 코드를 채워 멋진 결과물을 확인해 봐요.
# 1) 처음 물품 수와 물품 정보를 입력받습니다.
n = int(input())
initial_rows = [input().split() for _ in range(n)]
# 2) 추가할 물품, 제거할 이름, 조회할 이름을 입력받습니다.
add_row = input().split()
remove_name = input()
query_name = input()
# 3) TODO: 딕셔너리를 만들고 물품 정보를 차례로 처리하세요.

dct_items = {}

for i in range(n):
    dct_items[initial_rows[0]] = int(initial_rows[1])

if add_row[0] not in dct_items.keys():
    dct_items[add_row[0]] = int(add_row[1])
else:
    dct_items[add_row[0]] += int(add_row[1])





# 4) TODO: 조회 결과, 남은 목록, 종류 수를 result에 준비하세요.
result = ""
# 5) 준비한 결과를 출력하세요.
print(result)
