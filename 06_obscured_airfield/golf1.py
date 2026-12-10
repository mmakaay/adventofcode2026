import re;C={};p=C.setdefault
for i in open(0):
 l,*c=re.findall(r'\d+',i)
 for t in c:p(l,set()).add(t);p(t,set()).add(l)
while C.keys()-(D:={k for k in C if len(C[k])<4}):C={k:C[k]-D for k in C.keys()-D}
print(*C)
