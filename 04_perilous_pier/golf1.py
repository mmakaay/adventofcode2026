print(sum(next(l for l in range(1,9)if all(3>len({*B[:-1][i::l],'?'})for i in range(l)))for B in open(0)))

