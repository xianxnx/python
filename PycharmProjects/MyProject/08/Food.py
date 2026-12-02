import Fridge

LG=Fridge.Fridge()
apple=Fridge.Food()

LG.open()
LG.put(apple)
LG.close()

print(LG.foods)