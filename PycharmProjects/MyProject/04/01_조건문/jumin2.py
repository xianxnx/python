j=input('주민등록번호: ')

first = (int(j[0]) * 2 +
         int(j[1]) *3 +
         int(j[2]) *4 +
         int(j[3]) *5 +
         int(j[4]) *6 +
         int(j[5]) *7 +
         int(j[7]) *8 +
         int(j[8]) *9 +
         int(j[9]) *2 +
         int(j[10]) *3 +
         int(j[11]) *4 +
         int(j[12]) *5)
print(first)
second = first % 11
print(second)
third = 11 - second
print(third)
if third != j[13]:
    print('유효하지 않음')
else:
    print('유효함')
