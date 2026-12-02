class Fridge:
    isOpened=False
    foods = []

    def open(self):
        self.isopened=True
        print('[info] 냉장고 문이 열렸습니다')

    def put(self, thing):
        if self.isOpened:
            self.foods.append(thing)
            print(f"[ INFO ] 냉장고에 {thing} 넣었습니다.")
        else:
            print('[info] 냉장고 문이 딛혔습니다')

    def close(self):
        self.isopened=False
        print('[info] 문을 닫았습니다')


class Food:
    pass

