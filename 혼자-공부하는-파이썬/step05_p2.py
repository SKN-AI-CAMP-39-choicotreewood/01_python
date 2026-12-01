# [튜터의 따뜻한 응원 한마디 🌱]
# 처음이어도 괜찮아요! 차근차근 코드를 채워 멋진 결과물을 확인해 봐요.
# 1) 표의 행과 열의 수를 읽어 보세요.
row_count = int(input())
column_count = int(input())
# 2) 표에 들어갈 정수들을 한 줄에서 읽어 보세요.
values = list(map(int, input().split()))
# 3) 표를 만들고 전체 및 행별 합계를 준비해 보세요.
# TODO: 값을 표로 정리하고 합계들을 구하세요.

row_sum_list = []
for i in range(row_count):
    row_sum_list += [values[i*column_count:i*column_count + column_count]]

row_sum = ""
for n in range(len(row_sum_list)):
    row_sum += str(sum(row_sum_list[n]))
    if n <= len(row_sum_list) - 1:
        row_sum += " "





result = f"""전체 합계: {sum(values)}
행별 합계: {row_sum}
"""
# 4) 정해진 형식으로 결과를 출력해 보세요.
print(result)
