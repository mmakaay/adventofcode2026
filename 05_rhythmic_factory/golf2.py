B=[]
for n in input().split():
 if n[1]in'*/':e='x'+n[1:-1].replace('/','//')
 elif'-'in n:e='int(str(x).replace(*%r))'%n[1:5:3]
 elif'o'in n:e="int('%o'%x)"
 elif'b'in n:e='x//10'
 else:e='x*10+'+n[1:-1]
 B+=e,
S={0}
while S!=(S:=S|{v for x in S for e in B if(v:=eval(e))<1e4}):0
print(sum(S))
