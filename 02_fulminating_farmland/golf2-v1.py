from collections import*
s="oygbvr"*1024;i=s.find;p=-1;C=Counter(input().strip())
def R(c,U):
 T=[]
 if not U:return 0,T
 for W in U:d,r=R(W,U-{W});T+=[(((i(W)-i(c))%6 or 6)+d,[W]+r)]
 return max(T)
_,B=R("r",set(C))
for c in[W for W in B for _ in range(C[W])]:p=s.find(c,p+1)
print(p+1)

# Noooo... wait... this works but it can be so much simpler!!!
# Should have realized earlier, but given the really small list of
# very structured waypoints to work with, we can figure out optimum
# ordering manually, and no recursive path finding is required.
# 
# These are the best jumps:
#
# x -> x : waypoint letter to same waypoint letter, these need to process in sequence
# r -> v : 5
# r -> b : 4
# r -> .. etc..
# So we want to process r, then v
# v -> b = 4
# v -> g = e
# v -> .. etc ..
# So after v, b is the best next
# If we follow this, the next best mapping is:
# r -> v -> b -> g -> y -> o
#
# This is kind of the waypoints in reverse. I think that we can sort the list
# of waypoints to visit based on this. Take for example: groovyyoyo
# Following the sorting order, we get: rvgyyyoooo
# We stated x -> x as the optimum and that is automatically taken care of by
# the sorting of the waypoints. And for each x -> y transition, the sorting
# has lined up the next best waypoint from sorting too.
#
# Waypoint b is missing, but that resolves nicely. Starting from v, waypoint
# b would be optimal, but here we get g, which is still the longest stretch
# with b missing.
#
# Oh boy, moving this golf solution aside, and writing a new one based on this :-)
