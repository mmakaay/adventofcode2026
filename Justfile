# Show this help
help:
    @just --list

# pytest -x
test:
    #!/bin/bash
    cd "{{invocation_directory()}}"
    watch -c -n 1 "pytest --color yes -x"

# part1.py < input.txt
example1:
    #!/bin/bash
    cd "{{invocation_directory()}}"
    watch -c -n 1 "python3 ./part1.py < example.txt"

# part1.rs < input.txt
rust1:
    #!/bin/bash
    cd "{{invocation_directory()}}"
    rustc part1.rs -o part1
    ./part1 < input.txt

# golf1.py < input.txt
golf1:
    #!/bin/bash
    cd "{{invocation_directory()}}"
    watch -c -n 1 "python3 ./golf1.py < input.txt"

# part1.py < input.txt
run1:
    #!/bin/bash
    cd "{{invocation_directory()}}"
    watch -c -n 1 "python3 ./part1.py < input.txt"

# part2.py < example.txt
example2:
    #!/bin/bash
    cd "{{invocation_directory()}}"
    watch -c -n 1 "python3 ./part2.py < example.txt"

# golf2.py < input.txt
golf2:
    #!/bin/bash
    cd "{{invocation_directory()}}"
    watch -c -n 1 "python3 ./golf2.py < input.txt"

# part2.py < input.txt
run2:
    #!/bin/bash
    cd "{{invocation_directory()}}"
    watch -c -n 1 "python3 ./part2.py < input.txt"

# part2.rs < input.txt
rust2:
    #!/bin/bash
    cd "{{invocation_directory()}}"
    rustc part2.rs -o part2
    ./part2 < input.txt


# run pyright checks
check:
    #!/bin/bash
    cd "{{invocation_directory()}}"
    pyright test_part* part?.py

