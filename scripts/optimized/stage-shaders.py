"""Stage only the verified VODKA 0.8.1 replacement DXIL for a clean CI build."""
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys
import zipfile

# https://github.com/skuza-oss/vodka/releases/tag/v0.8.1
ARCHIVE = "e12bd35aa927ef22825e6ae130b85f83de66baf06bf6e869c755f0d3662de040"
INPUTS = {
    "shaders": "69d411d68cc38394c202d88a0220d841ca1b583c",
    "apps/larp/build.rs": "bf8c9d18ff2a2d7b7700425df87ed698cb6865ac",
    "crates/larp-gpu/src/retired_shaders.rs": "d4c94d34c3f5e67f16473f8b7e742d5a30879fdf",
}


def fingerprint(files):
    pack = sha256()
    for name in sorted(files):
        pack.update(name.encode() + b"\0" + sha256(files[name]).digest())
    return pack.hexdigest()


def read_release(archive):
    with archive.open("rb") as stream:
        if sha256(stream.read()).hexdigest() != ARCHIVE:
            raise ValueError("Unexpected upstream archive digest")
        stream.seek(0)
        with zipfile.ZipFile(stream) as z:
            prefix = "shader-replace/"
            files = {n[len(prefix):]: z.read(n) for n in z.namelist() if n.startswith(prefix)}
    if len(files) != 183 or any(not re.fullmatch(r"(?:nvidia-od/)?[a-f0-9]{16}\.[a-z]+\.[a-z]+", n)
                                for n in files):
        raise ValueError("Unexpected shader manifest")
    return files


def stage(files, target):
    # Check every local output before replacing compiler-dependent binaries.
    updates = {}
    for name, data in files.items():
        dest = target / name
        if not dest.is_file() or dest.is_symlink() or not dest.resolve().is_relative_to(target.resolve()):
            raise ValueError(f"Unexpected output path for {name}")
        if dest.read_bytes() != data:
            if not name.endswith(".dxil"):
                raise ValueError(f"Shader declaration differs from release: {name}")
            updates[dest] = data
    for dest, data in updates.items():
        dest.write_bytes(data)
    print(f"Staged {len(updates)} differing DXIL files. Verified {len(files)} release members.")


def verify_package(files, package):
    with zipfile.ZipFile(package) as z:
        names = [name for name in z.namelist() if name.startswith("shader-replace/")]
        expected = {"shader-replace/" + name: data for name, data in files.items()}
        if sorted(names) != sorted(expected):
            raise ValueError("Missing, extra or duplicate replacement in portable ZIP")
        for name in names:
            if z.read(name) != expected[name]:
                raise ValueError(f"Portable ZIP has different bytes for {name}")
    print(f"Matched {len(names)} portable ZIP entries to the official archive.")


if __name__ == "__main__":
    for path, oid in INPUTS.items():
        actual = subprocess.check_output(["git", "rev-parse", "HEAD:" + path], text=True).strip()
        if actual != oid:
            sys.exit(f"Review shader inputs before shipping a different revision of {path}")
    files = read_release(Path(sys.argv[1]))
    launcher = Path("launcher/src-tauri/src/pcsetup.rs").read_text(encoding="utf-8")
    if f'const SHADER_PACK_SHA256: &str = "{fingerprint(files)}";' not in launcher:
        sys.exit("The verified release pack does not match the launcher fingerprint")
    if len(sys.argv) == 3:
        verify_package(files, Path(sys.argv[2]))
    else:
        stage(files, Path("target/shader-replace"))
