import struct
import zlib
import re
import collections
import httpx

from scripts.trends import compare

url = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"


def main() -> None:
    with httpx.stream("GET", url, follow_redirects=True, timeout=45) as response:
        response.raise_for_status()
        data = next(response.iter_bytes(512000))

    # Outer ZIP stores the XLSX without compression. Read only the beginning
    # of the first worksheet, leaving shared string IDs as opaque local keys.
    pos = data.index(b"xl/worksheets/sheet1.xml")
    header = pos - 30
    assert data[header:header+4] == b"PK\x03\x04"
    start = pos + sum(struct.unpack_from("<HH", data, header + 26))
    xml = zlib.decompressobj(-15).decompress(data[start:], 8000000)
    rows = re.findall(rb"<row .*?</row>", xml)[1:2001]
    if len(rows) != 2000:
        raise ValueError("Worksheet layout changed")
    records = [dict(re.findall(rb'<c r="([A-H])\d+"[^>]*><v>([^<]+)', row)) for row in rows]

    print({chr(k): len({r.get(bytes([k])) for r in records}) for k in range(65,73)})
    units = collections.Counter()
    for row in records:
        if float(row[b"F"]) > 0 and int(row[b"D"]) > 0:
            units[int(float(row[b"E"]) * 24)] += int(row[b"D"])
    print(sorted(units.items()))
    print(compare([units.get(i) for i in range(min(units), max(units)+1)]))


if __name__ == "__main__":
    main()
