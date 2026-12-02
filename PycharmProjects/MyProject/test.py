class Person:

    def __init__(self, name, age):
        self.name = name
        self.age = age

    def myFun(self):
        print('NAME:',self.name)
        print('AGE:', self.age)

p1 = Person('john', 28)
p1.age=29
p1.myFun()
