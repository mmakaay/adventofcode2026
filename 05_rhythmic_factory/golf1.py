B=[]
for n in input().split():
 if n[1]in'*/':f=lambda x,s=n[1:-1].replace('/','//'):eval(f'{x}{s}')
 elif'-'in n:f=lambda x,n=n:int(str(x).replace(n[1],n[4]))
 elif'o'in n:f=lambda x:int('%o'%x)
 elif'b'in n:f=lambda x:x//10
 else:f=lambda x,v=int(n[1:-1]):x*10+v
 B+=f,
S={0}
exec('S|={f(x)for x in S for f in B};'*3)
print(sum(S))
