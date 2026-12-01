# [튜터의 따뜻한 응원 한마디 🌱]
# 처음이어도 괜찮아요! 차근차근 코드를 채워 멋진 결과물을 확인해 봐요.
# 1) 초기 물건 수와 목록을 읽어 보세요.
n = int(input())
items = input().split()
# 2) 추가, 삽입, 제거, 확인에 필요한 값을 읽어 보세요.
append_value = int(input())
insert_index, insert_value = map(int, input().split())
remove_value = int(input())
query_value = int(input())
# 3) 목록을 바꾸고 확인 결과와 합계를 준비해 보세요.
# TODO: 목록을 바꾸고, 포함 여부와 합계를 담으세요.
items += [append_value]
new_items = []
for i in range(len(items)):
    if i != insert_index:
        new_items += [int(items[i])]
    else:
        num = int(items[i])
        new_items += [int(insert_value)]
        new_items.append(num)
if insert_index == len(items):
    new_items.append(insert_value)

if remove_value in new_items:
    new_items.pop(new_items.index(remove_value))





result = f"""목록: {new_items}
포함 여부: {"있음" if query_value in new_items else "없음"}
합계: {sum(new_items)}
"""

# 4) 정해진 형식으로 결과를 출력해 보세요.
print(result)
