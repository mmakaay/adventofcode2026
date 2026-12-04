B=open(0).read().replace("\n","")
print(next(l for l in range(1,9999)if all(3>len({*B[i::l],'?'})for i in range(l))))
