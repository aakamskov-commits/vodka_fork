"""Run one Cargo test selection and reject empty or ignored-only results."""
import re
import subprocess
import sys

with subprocess.Popen(
    ["cargo", "test", "--locked", *sys.argv[1:]], stdout=subprocess.PIPE
) as process:
    passed = False
    for line in process.stdout:
        sys.stdout.buffer.write(line)
        if re.match(rb"^test result: ok\. [1-9][0-9]* passed;", line):
            passed = True
    code = process.wait()
if code:
    sys.exit(code)
if not passed:
    sys.exit("No passing tests in this selection")
