D,B,C=[l.split()[-1]for l in open(0)];L=len(D);S=int(B)+10**14-1
for x in range(S,S+int(C)):
 while x>=L:x-=L;n=int((8*x+1)**.5)+1>>1;x=(n-1)*(n+4)//2-x
 print(end=D[x])
