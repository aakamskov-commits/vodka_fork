"""Run one Cargo selection and surface failures in GitHub check annotations."""
import os
import re
import subprocess
import sys

selection = " ".join(sys.argv[1:])
failed = []
passed = False
panic_lines = 0
with subprocess.Popen(
    ["cargo", "test", "--locked", *sys.argv[1:]], stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
) as process:
    for line in process.stdout:
        sys.stdout.buffer.write(line)
        if re.match(rb"^test result: ok\. [1-9][0-9]* passed;", line):
            passed = True
        match = re.match(rb"^test ([\w:]+) \.\.\. FAILED", line)
        if match:
            failed.append(match[1].decode("ascii"))
        if b"panicked at " in line:
            panic_lines = 5
        if panic_lines:
            failed.append(line.decode("utf-8", errors="replace").strip()[:300])
            panic_lines -= 1
        if line.startswith(b"error["):
            failed.append(line.decode("utf-8", errors="replace").strip())
    code = process.wait()
if code or not passed:
    reason = f"cargo exited {code}" if code else "No passing tests"
    message = f"{selection}: {reason} {' '.join(failed[:10])}"
    if os.getenv("GITHUB_ACTIONS"):
        print("::error::" + message.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A"))
    sys.exit(code or message)
