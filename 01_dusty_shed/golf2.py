c={}
for x in map(int,open(0)):c[x]=c.get(x,0)+1
a=sorted(c,key=lambda x:c[x])
print(a[0]*a[1]*a[2])
