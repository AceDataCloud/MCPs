"""Verify an uploaded VSIX against the exact public Marketplace entry."""

import hashlib
import io
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

QUERY = "https://marketplace.visualstudio.com/_apis/public/gallery/extensionquery"
ASSET_HOSTS = {
    "acedatacloud.gallerycdn.vsassets.io",
    "acedatacloud.gallery.vsassets.io",
    "marketplace.visualstudio.com",
}
ICON_ASSET = "Microsoft.VisualStudio.Services.Icons.Default"
VSIX_ASSET = "Microsoft.VisualStudio.Services.VSIXPackage"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


OPENER = urllib.request.build_opener(NoRedirect())


def read(request):
    with OPENER.open(request, timeout=20) as response:
        return response.read()


def sha256(contents):
    return hashlib.sha256(contents).hexdigest()


def describe_vsix(file):
    with zipfile.ZipFile(file) as package:
        manifest = json.loads(package.read("extension/package.json"))
        extension_id = manifest["publisher"] + "." + manifest["name"]
        icon = package.read("extension/" + manifest["icon"])
        return extension_id, manifest["version"], sha256(icon)


def flags(record):
    return {flag.strip() for flag in record.get("flags", "").split(",")}


def asset_bytes(url):
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https" or parsed.netloc not in ASSET_HOSTS:
        raise ValueError("Unexpected VS Code Marketplace asset origin")
    return read(url)


def verify_once(extension_id, version, expected_icon):
    # IncludeVersions, IncludeFiles, IncludeAssetUri, ExcludeNonValidated.
    query = {"filters": [{"criteria": [{"filterType": 7, "value": extension_id}]}], "flags": 163}
    request = urllib.request.Request(
        QUERY,
        data=json.dumps(query).encode(),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json;api-version=7.2-preview.1",
        },
    )
    extensions = json.loads(read(request))["results"][0]["extensions"]
    publisher, name = extension_id.split(".", 1)
    entry = next((e for e in extensions if e["publisher"]["publisherName"] == publisher and e["extensionName"] == name), {})
    if "public" not in flags(entry):
        return "extension is not public yet"
    published = next((v for v in entry.get("versions", []) if v["version"] == version), {})
    if "validated" not in flags(published):
        return "version is not validated yet"
    assets = {asset["assetType"]: asset["source"] for asset in published.get("files", [])}
    if not assets.get(ICON_ASSET) or not assets.get(VSIX_ASSET):
        return "Gallery icon or VSIX asset is not available yet"
    if sha256(asset_bytes(assets[ICON_ASSET])) != expected_icon:
        return "Gallery icon SHA-256 differs from the uploaded VSIX"
    if describe_vsix(io.BytesIO(asset_bytes(assets[VSIX_ASSET]))) != (extension_id, version, expected_icon):
        return "public VSIX identity, version or icon differs from the uploaded VSIX"
    return None


def main(package_path, extension_id, version):
    actual_id, actual_version, icon = describe_vsix(package_path)
    if (actual_id, actual_version) != (extension_id, version):
        raise SystemExit("Uploaded VSIX has an unexpected identity or version")

    deadline = time.monotonic() + 600
    while True:
        try:
            pending = verify_once(extension_id, version, icon)
        except urllib.error.HTTPError as error:
            pending = f"Marketplace returned HTTP {error.code}"
        except (urllib.error.URLError, TimeoutError, zipfile.BadZipFile) as error:
            pending = f"Marketplace readback returned {type(error).__name__}"
        if pending is None:
            print(f"Verified public Marketplace VSIX and icon for {extension_id}@{version}, SHA-256 {icon}")
            return
        if time.monotonic() >= deadline:
            raise SystemExit(f"Could not verify {extension_id}@{version}: {pending}")
        print(f"Waiting for {extension_id}@{version}: {pending}", flush=True)
        time.sleep(15)


if __name__ == "__main__":
    main(*sys.argv[1:])
