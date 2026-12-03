e=enumerate
T={x+y*1j for y,r in e(open(0))for x,t in e(r)if'#'==t}
print(sum(T>{p+d*1j,q+d*1j}for p in T for q in T if(d:=q-p).real>0<=d.imag))
