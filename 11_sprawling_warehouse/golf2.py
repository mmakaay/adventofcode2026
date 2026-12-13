I=1<<99;Q=[(2026,)*2]
for l in[*open(0)][::-1]:
 if T:=l.split():
  s="a"in T[2]or-1;V=int(T[2+2*(s>0)]);x=-I,I,1,0
  if T[8:]:b=int(T[8]);x=(-I,b-1,b,I)if"<"in l else(b+1,I,-I,b)
  W=sorted((max(p,q),min(r,t))for L,H in Q for(p,r),q,t in((sorted((s*(L-V),s*(H-V))),*x[:2]),((L,H),*x[2:])));Q=[]
  for L,H in W:
   if L>H:0
   elif Q and L==Q[-1][1]+1:Q[-1]=Q[-1][0],H
   else:Q+=(L,H),
print(sum(H-L+1 for L,H in Q))
