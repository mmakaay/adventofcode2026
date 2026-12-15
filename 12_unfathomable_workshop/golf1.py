from heapq import*;import sys
e=enumerate;M={};R={}
I={"N":(0,-1),"E":(1,0),"S":(0,1),"W":(-1, 0)}
def K(n,j):
 C={(x,y):j[t]for y, row in e(R[str(n)])for x,t in e(row)}
 def _(k,C):
  K,k=k;H=set();J=C[K]
  for j in I:
   if j!=k and(L:=k+j)in J:H.add(((K,j),J[L]))
  x,y=K;dx,dy=I[k]
  if(b:=(x+dx,y+dy))in C:H.add(((b,"SNWE"["NSEW".index(k)]),1))
  return H
 return F({V:(v,V)for V,v in P.items()},lambda door:_(door, C))
def F(d,f):
 r={}
 for g,w in d.items():
  t={w:0};i=[(0,w)]
  while i:
   T,u=heappop(i)
   if T>t[u]:continue
   for h,k in f(u):
    l=T+k
    if h not in t or l<t[h]:t[h]=l;heappush(i,(l,h))
  for k,l in d.items():
   if g!=k and l in t:r[g+k]=t[l]
 return r
S=iter(sys.stdin.read().split("\n\n"));N=lambda c:next(S).split(c)
while True:
 try:n=N('"')[1];R[n]=N("\n");M[n]={(x,y)for y,r in e(N("\n"))for x,c in e(r)if c=="."}
 except:break
P={"N":((c:=(s:=len(R['T']))//2),0),"E":(s-1,c),"S":(c,s-1),"W":(0,c)}
def W(N):
 def _(xy):x,y=xy;return[(v,1)for m,n in I.values()if(v:=(x+m,y+n))in N]
 return _
Q={n:F(P,W(q))for n,q in M.items()}
for _ in range(9):Q={n:K(n,Q)for n in M}
print(Q["T"]["WE"])
