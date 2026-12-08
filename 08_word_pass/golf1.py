S,B,L=[l.split()[-1]for l in open(0)];B=int(B)-1;L=int(L)+B;i=0
while len(S)<L:S+=S[i:i-~i][::-1];i+=1
print(S[B:L])
