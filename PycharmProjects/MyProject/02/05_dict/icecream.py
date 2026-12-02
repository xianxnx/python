icecream = {'Tankboy': [1200, 5],
            'Pollapo': [1200, 7],
            'Ppangppare': [1800, 6],
            'Worldcorn': [1500, 3],
            'Melona': [1000, 10],
            'Heathunting': [1200, 4]}



print(icecream['Worldcorn'][0])
print(icecream['Worldcorn'][1])

for k, v in icecream.items():
    if v[1] == 7:
        print(k)

for k,v in icecream.items():
    if v[0] == 1200:
        print(k, v)

icecream['babamba']= [700,20]
print(icecream)

