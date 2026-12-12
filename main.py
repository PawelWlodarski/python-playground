from src.neural.first.Value import Value
from src.neural.first.Visualisation import draw_dot

def main():
    a=Value(2,label='a')
    b=Value(-3,label='b')
    c=Value(10,label='c')
    e=a*b
    e.label='e'
    d= e+c
    d.label='d'
    f= Value(-2.0,label='f')
    L=d*f

    draw_dot(L).render("graph", view=True)


    print("koniec")

if __name__ == "__main__":
    main()