from Person import Person

class Student(Person):
    def study(self):
        print("열공열공")

lee = Student()
print(lee.eyes)
lee.eat()

kim=Student()
print(kim.nose)
kim.sleep()
kim.study()