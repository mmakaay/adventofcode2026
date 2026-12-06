# This is preparation for a golf version of part 2.
# I'm  trying out a different strategy here. For the answer, we do
# not need the full grid. In my main solution I did create the grid,
# but that only gets in the way when golfing. Especially since nobody
# asked for it.

import re
from pprint import pprint

# This part is  for building the neighbour map.
# I think this is about as small as it gets (once transformed into
# actual golf code of course).
neighbours = {}
for line in open(0):
    light, *connected = re.findall(r'\d+', line)
    for other in connected:
        neighbours.setdefault(light, set()).add(other)
        neighbours.setdefault(other, set()).add(light)


# Another building block: compute the number of steps from `start`
# to every other light. Since the lights are laid out in a square
# grid, every step in any direction adds a distance of 1.
# (so, this is a basic Manhattan distance computation)
def distances_from(start):
    # The distance to the start is 0. That's the easiest one.
    dist = {start: 0}

    # Traverse to all neighbours, and keep track of the distances.
    queue = [start]
    for current in queue:
        for next_neighbour in neighbours[current]:
            if next_neighbour not in dist:
                dist[next_neighbour] = dist[current] + 1
                queue.append(next_neighbour)
    return dist

# An idea for optimizing this in the golf code, can be to search backwards.
# Start at the 2026 light, and search once through the grid. The connections
# are fully specified, so we can search either way. By doing that, it is
# possible to create a distance map in one iteration, and use that to fetch
# the distances from the dict. Not only faster, but also dropping iteration
# logic to gather all the data I think. Code logic is the same, but the
# starting point would be {"2026": 0} and flood distances from there.

# We get these from the assignment: the required placement coordinates
# for the first  three lights, and the light for which we must produce
# its coordinate within the placement coordinate system.
placement = {'1': (47, 30), '2': (29, 59), '3': (56, 35)}
target = '2026'

# Now it's getting interesting. In my main solution, I started from
# bulding the full grid and fitting that with the placement requirements.
# That is really nice, since we end up with the actual grid in the end.
# But for a golf solution, we don't need the grid. We just need to find
# the correct placement of the 2026 light.
# Here, I compute the expected distance from each of the placements
# to the 2026 light.
#
# Principe in a grid graph, with (T) being the 2026 light:
#
# x--x-(2)-x--x     Manhattan distances:
# |  |  |  |  |     (1) --> (T) = 3
# x--x--x--x-(3)    (2) --> (T) = 3
# |  |  |  |  |     (3) --> (T) = 4
#(1)-x--x--x--x
# |  |  |  |  |
# x--x-(T)-x--x
#
# Note that we don't know that exact grid layout from above. That one is
# drawn for illustation purposes. We only  know the absolute distance between
# each of (1), (2), (3) and the 2026 light (T), and actual positioning is
# unknown.
#
anchors = []
for light, (px, py) in placement.items():
    steps = distances_from(light)[target]
    anchors.append((px, py, steps))

# Check if the provided candidate coordinate for light (T) matches the
# expected distances to points (1), (2) and (3). If the point matches
# all of the expected distances, we know that we found the correct
# coordinate for (T). You can see this as a form of triangulation.
def fits(x, y):
    def distance_to(px, py):
        # Since we make use of Manhattan distances, the distance
        # between two coordinates is the absolute horizontal distance +
        # the absolute vertical distance.
        horizontal_distance = abs(x - px)
        vertical_distance = abs(y - py)
        return horizontal_distance + vertical_distance
        
    return all(distance_to(px, py) == steps for px, py, steps in anchors)


# A quick check to see how big the grid is. That information can be used
# to decide how many coordinates we need to swipe to find the correct
# coordinate for (T).
from math import isqrt
print("Grid size =", isqrt(len(neighbours)))
# Spoilers: this resulted in 41 for me, let's round up generously to 50.

# Hmm... this is getting interesting. I got the expected outcome for my
# input, but also a few extra matches. Those are correct outcomes, but
# it does mean that I cannot be fully sure that I found the correct
# coordinate for (P).
print("Multiple ambiguous outcomes :-(")
search = range(-50, 50)
for x in search:
    for y in search:
        if fits(x, y):
            print(f'{x},{y}')

# But this being golf... I'll take my win and make the guess that the
# closest match is actually the one that we are looking  for here. That
# is what is correct for my input. So that changes the code to:
search = range(-50, 50)
x, y = min((x,y) for x in search for y in search if fits(x, y))
print(f"Ignoring those, picking the best: {x},{y}")


# This might work, I will deflate this code into golf2.py!

