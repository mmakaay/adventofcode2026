10 rem aoc 2026, part 1: dusty shed
20 dim c%(999)
25 print "opening input ..."
30 open 2,8,2,"input,s,r"
35 print "input opened, reading numbers"
36 l=0
40 input#2,n:s=st:c%(n)=c%(n)+1:l=l+1
45 print "line"str$(l)" value"str$(n)"  ":print chr$(145);
50 if s=0 then 40
55 print
56 print "closing input ..."
60 close 2
61 print
65 print "finding three largest numbers ..."
70 p=1
80 for k=1 to 3:m=0:b=0
90 for i=0 to 999:if c%(i)>m then m=c%(i):b=i
100 next i
105 print "[";k;"] ";b
110 p=p*b:c%(b)=0:next k
120 print "multiplied: ";p
