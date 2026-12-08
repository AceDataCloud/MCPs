"""Select standalone FastGPT packages and publish their verified author assets."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile


# Public native service packages in this monorepo. Face Transform is published from
# FaceTransformFastGPT. Chat models use the unified FastGPT model provider.
SERVICE_PLUGIN_IDS = {
    "acemusic": "acedataAceMusic",
    "fish": "acedataFishAudio",
    "flux": "acedataFlux",
    "grok": "acedataGrok",
    "happyhorse": "acedataHappyHorse",
    "kling": "acedataKling",
    "midjourney": "acedataMidjourney",
    "minimax": "acedataMiniMax",
    "nanobanana": "acedataNanoBanana",
    "openai": "acedataGptImage",
    "qwen-image": "acedataQwenImage",
    "seedance": "acedataSeedance",
    "seedream": "acedataSeedream",
    "serp": "acedataGoogleSearch",
    "suno": "acedataSuno",
    "veo": "acedataVeo",
    "wan": "acedataWan",
}


def cmd(*args):
    return subprocess.check_output(args, text=True).strip()


def check_plugin_id(manifest):
    service = Path.cwd().parent.name
    if service not in SERVICE_PLUGIN_IDS or manifest["pluginId"] != SERVICE_PLUGIN_IDS[service]:
        raise ValueError(f"Unexpected FastGPT plugin ID for {service}")


def select(base):
    packages = sorted(SERVICE_PLUGIN_IDS)
    if base and base.strip("0"):
        paths = cmd("git", "diff", "--name-only", "--no-renames", base, "HEAD").splitlines()
        if not {".github/workflows/fastgpt.yml", "scripts/release_fastgpt.py"}.intersection(paths):
            packages = [s for s in packages if any(p.startswith(s + "/fastgpt/") for p in paths)]
    return packages


def prepare():
    out = Path("out")
    archive, = list(out.glob("*.pkg"))
    with zipfile.ZipFile(archive) as packed:
        raw = packed.read("manifest.json")
    manifest = json.loads(raw)
    check_plugin_id(manifest)
    if manifest["version"] != json.loads(Path("package.json").read_text())["version"]:
        raise ValueError("packed manifest and package versions differ")
    archive = archive.replace(out / (manifest["pluginId"] + ".pkg"))
    metadata = out / "manifest.json"
    metadata.write_bytes(raw)
    (out / "SHA256SUMS").write_text("".join(
        f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}\n" for f in (archive, metadata)
    ))


def publish():
    out = Path("out")
    manifest = json.loads((out / "manifest.json").read_bytes())
    check_plugin_id(manifest)
    directory = Path.cwd().parent.name
    tag = f"fastgpt-{directory}-v{manifest['version']}"
    repo = os.environ["GITHUB_REPOSITORY"]
    source = os.environ["GITHUB_SHA"]
    # The tag may exist from a retry or an unrelated subsequent main commit.
    refs = cmd("git", "ls-remote", "--tags", "origin", "refs/tags/" + tag)
    if refs:
        cmd("git", "fetch", "--no-tags", "origin", "refs/tags/" + tag)
        revision = cmd("git", "rev-parse", "FETCH_HEAD^{commit}")
        package = directory + "/fastgpt"
        if cmd("git", "rev-parse", revision + ":" + package) != cmd("git", "rev-parse", source + ":" + package):
            raise ValueError(f"Source changed without a version bump for {tag}")
        source = revision
    notes = f"Standalone FastGPT package. [Source](https://github.com/{repo}/tree/{source}/{directory}/fastgpt)."
    if subprocess.run(["gh", "release", "view", tag, "-R", repo, "--json", "id"], stdout=subprocess.DEVNULL).returncode:
        cmd("gh", "release", "create", tag, *map(str, sorted(out.iterdir())), "-R", repo, "--target", source,
            "--latest=false", "--title", f"{manifest['pluginId']} {manifest['version']}", "--notes", notes)
    release = json.loads(cmd("gh", "api", f"repos/{repo}/releases/tags/{tag}"))
    if release["draft"] or release["prerelease"] or release["tag_name"] != tag:
        raise ValueError(f"Unexpected release state for {tag}")
    # ZIP timestamps can differ between identical builds; verify the published bytes against
    # their release checksum and check the embedded manifest against the validated source.
    with tempfile.TemporaryDirectory() as tmp:
        cmd("gh", "release", "download", tag, "-R", repo, "-D", tmp)
        files = Path(tmp)
        pkg = manifest["pluginId"] + ".pkg"
        for name in (pkg, "manifest.json", "SHA256SUMS"):
            asset, = [a for a in release["assets"] if a["name"] == name]
            if asset["digest"] != "sha256:" + hashlib.sha256((files / name).read_bytes()).hexdigest():
                raise ValueError(f"Release digest mismatch for {name}")
        expected = "".join(f"{hashlib.sha256((files / n).read_bytes()).hexdigest()}  {n}\n" for n in (pkg, "manifest.json"))
        with zipfile.ZipFile(files / pkg) as packed, zipfile.ZipFile(out / pkg) as built:
            if sorted(packed.namelist()) != sorted(built.namelist()) or any(
                packed.read(name) != built.read(name) for name in built.namelist()
            ):
                raise ValueError("Published package contents differ from the validated build")
            if packed.read("manifest.json") != (files / "manifest.json").read_bytes():
                raise ValueError("Release archive and manifest differ")
        if (files / "SHA256SUMS").read_text() != expected or json.loads((files / "manifest.json").read_bytes()) != manifest:
            raise ValueError(f"Published assets do not match {tag}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["select", "prepare", "publish"])
    parser.add_argument("base", nargs="?", default="")
    args = parser.parse_args()
    if args.operation == "select":
        print(json.dumps(select(args.base)))
    elif args.operation == "prepare":
        prepare()
    else:
        publish()
