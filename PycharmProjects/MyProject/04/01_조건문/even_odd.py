num1 = int(input("입력1: "))
num2 = int(input("입력2: "))

if num1 >= num2:
    print(f'큰수: {num1}')
    bignum = num1
else:
    print(f'큰수: {num2}')
    bignum = num2

if bignum % 2 == 0:
    print('짝홀수: even number')
else:
    print('짝홀수: odd number')

