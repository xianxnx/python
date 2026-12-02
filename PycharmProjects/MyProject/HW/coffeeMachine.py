coffee_price = 300
last_coffee = 10
change = 10000   # 자판기가 보유한 거스름돈

print("----------------------")
print("커피 자판기입니다.")
print(f"커피 가격: {coffee_price}원")
print("----------------------")

while True:
    # 품절 처리 + 남은 거스름돈 출력
    if last_coffee <= 0:
        print("\n커피가 모두 소진되었습니다. 판매를 종료합니다.")
        print(f"자판기에 남은 거스름돈: {change}원")
        break

    print(f"\n남은 커피: {last_coffee}잔")
    coffee = int(input("커피 수량을 선택해주세요: "))

    if coffee > last_coffee:
        print(f"재고가 부족합니다. 최대 {last_coffee}잔까지 주문 가능합니다.")
        continue

    total = coffee_price * coffee
    print(f"총 금액: {total}원")

    money = int(input("돈을 넣어주세요: "))

    if money < total:
        print(f"돈이 {total - money}원 부족합니다. {money}원을 반환합니다.")
        continue

    return_money = money - total   # 손님에게 줄 거스름돈

    # 자판기 거스름돈이 부족한 경우
    if return_money > change:
        print(f"거스름돈이 부족합니다. {money}원을 반환합니다.")
        continue

    # 판매 처리
    last_coffee -= coffee
    change -= return_money

    if return_money > 0:
        print(f"커피 {coffee}잔 드릴게요. 거스름돈 {return_money}원입니다.")
    else:
        print(f"커피 {coffee}잔 드릴게요.")
    print(f"자판기에 남은 거스름돈: {change}원")