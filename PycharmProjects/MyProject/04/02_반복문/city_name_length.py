cities = ['seoul', 'daejeon', 'kimpo', 'suncheon', 'pusan']
short_city = []
long_city = []


max_len = 0
min_len = len(cities[0])
for city in cities:
    if len(city) > max_len:
        max_len = len(city)
    if len(city) < min_len:
        min_len = len(city)


for city in cities:
    if len(city) == max_len:
        long_city.append(city)
    elif len(city) == min_len:
        short_city.append(city)

print(f'Long Name City : {", ".join(long_city)}')
print(f'Short Name City : {", ".join(short_city)}')