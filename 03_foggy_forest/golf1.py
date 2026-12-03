e=enumerate
T={x+y*1j for y,r in e(open(0))for x,t in e(r)if'#'==t}
print(sum(T>{p+k,p+k*1j,p+k+k*1j}for p in T for k in range(1,99)))
