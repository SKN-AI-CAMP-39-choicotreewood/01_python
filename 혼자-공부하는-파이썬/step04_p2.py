# [튜터의 따뜻한 응원 한마디 🌱]
# 처음이어도 괜찮아요! 차근차근 코드를 채워 멋진 결과물을 확인해 봐요.
# 1) 요일, 시각, 회원 여부를 차례로 읽습니다.
weekday = int(input())
hour = int(input())
member = int(input())
# 2) 운영 시간과 요금에 맞는 결과를 정해 보세요.
# TODO: 운영 여부와 할인 조건을 확인하세요.
week_time = list(range(9, 19))
weekend_time = list(range(10, 16))

if weekday in [6, 7]:
    if hour not in weekend_time:
        result = "운영 종료"
    else:
        result = 12000
        if hour < 12:
            result -= 1000
        if member == 1:
            result -= 2000
        result = "요금: " + str(result) + "원"

else:
    if hour not in week_time:
        result = "운영 종료" 
    else:
        result = 10000
        if hour < 12:
            result -= 1000
        if member == 1:
            result -= 2000
        result = "요금: " + str(result) + "원"



# 3) 요금 또는 운영 결과를 출력합니다.
print(result)
