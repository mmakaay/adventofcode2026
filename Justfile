help:
    @just --list

test1:
    #!/bin/bash
    cd "{{invocation_directory()}}"
    ./part1.py < example.txt

watch1:
    #!/bin/bash
    cd "{{invocation_directory()}}"
    watch -n 1 "./part1.py < example.txt"

golf1:
    #!/bin/bash
    cd "{{invocation_directory()}}"
    watch -n 1 "python3 ./golf1.py < input.txt"

run1:
    #!/bin/bash
    cd "{{invocation_directory()}}"
    ./part1.py < input.txt

test2:
    #!/bin/bash
    cd "{{invocation_directory()}}"
    ./part2.py < example.txt

watch2:
    #!/bin/bash
    cd "{{invocation_directory()}}"
    watch -n 1 "./part2.py < example.txt"

golf2:
    #!/bin/bash
    cd "{{invocation_directory()}}"
    watch -n 1 "python3 ./golf2.py < input.txt"

run2:
    #!/bin/bash
    cd "{{invocation_directory()}}"
    ./part2.py < input.txt

