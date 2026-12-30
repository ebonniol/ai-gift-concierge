"""Fetch the licensed historical archive only. Never follow product links."""
import io
import zipfile
import httpx
from scripts.catalog import RAW

API = "https://www.kaggle.com/api/v1/datasets/"
SLUG = "promptcloud/walmart-product-data-2019"


def fetch() -> None:
    with httpx.Client(follow_redirects=True, timeout=60) as client:
        info = client.get(API + "view/" + SLUG).raise_for_status().json()
        if info.get("licenseNameNullable") != "CC0: Public Domain":
            raise ValueError("Review changed license before proceeding")
        response = client.get(API + "download/" + SLUG).raise_for_status()
        with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
            member, = archive.infolist()
            if not member.filename.endswith(".csv") or member.file_size > 60_000_000:
                raise ValueError("Unexpected archive")
            content = archive.read(member)
    if RAW.exists() and RAW.read_bytes() != content:
        raise ValueError("Snapshot changed. Preserve the previous version before importing.")
    RAW.write_bytes(content)


if __name__ == "__main__":
    fetch()
