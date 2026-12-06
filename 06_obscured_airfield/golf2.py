import re;C={}
for i in open(0):
 l,*c=re.findall(r"\d+",i)
 for t in c:C.setdefault(l,set()).add(t);C.setdefault(t,set()).add(l)
Q=list(D:={"2026":0})
for u in Q:
 for v in C[u]-D.keys():D[v]=D[u]+1;Q+=[v]
E=[(47,30,D["1"]),(29,59,D["2"]),(56,35,D["3"])];R=range(-50,50)
print(min(f"{x},{y}"for x in R for y in R if all(e==abs(x-a)+abs(y-b)for a,b,e in E)))
