from screen import inputs,menu
for x in inputs():
    print(len(x),*x)
for row in menu():
    print(*row)
