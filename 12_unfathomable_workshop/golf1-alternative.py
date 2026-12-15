from heapq import*
A=[s.split()for s in open(0).read().split('\n\n')];E=enumerate;R=0,1,2,3
def F(g,Q):
 n=len(g)-1;c=n//2*4;C={y*396+x*4:Q[t]for y,r in E(g)for x,t in E(r)};O=c,c*99+n*4+1,n*396+c+2,c*99+3;r={}
 for a in R:
  t={O[a]:0};h=[(0,O[a])]
  while h:
   T,v=heappop(h);k=v%4;p=v-k;u=C[p];q=v+(-394,6,394,-6)[k]
   for w,v in[(u[i],p+j)for j in R if(i:=k*4+j)in u]+[(1,q)]*(q-q%4 in C):
    w+=T
    if w<t.get(v,w+1):t[v]=w;heappush(h,(w,v))
  r|={a*4+b:t[O[b]]for b in R if O[b]in t}
 return r
Q={'.':dict.fromkeys(range(16),0),'#':{}}
for i in range(10):Q={a[1][1]:F(i and b or d,Q)for a,b,d in zip(*[iter(A)]*3)}
print(Q['T'][13])
