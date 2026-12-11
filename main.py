import os

try:
    from _json import make_scanner
except ImportError:  # pragma: no cover - CPython always ships _json
    make_scanner = None


class _Ctx:
    # Minimal context for the C JSON scanner: it only ever sees a flat
    # array of integers, so parse_int is the only hook that matters.
    parse_int = int
    parse_float = float
    parse_constant = float
    object_hook = None
    object_pairs_hook = None
    memo = {}
    strict = True


_scan = make_scanner(_Ctx()) if make_scanner is not None else None
_TRANS = bytes.maketrans(b" \n", b",,")


def solve(data):
    # Fast exact integer parsing: the input is plain decimal integers
    # separated by single spaces and LFs, so rewriting separators to
    # commas yields a JSON array that the C scanner parses (exact big
    # ints, no float anywhere) much faster than map(int, data.split()).
    if _scan is not None:
        text = "[" + data.translate(_TRANS).rstrip(b",").decode() + "]"
        nums = _scan(text, 0)[0]
    else:
        nums = list(map(int, data.split()))
    n, m = nums[0], nums[1]
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    ws = nums[4::3]
    us = nums[2::3]
    vs = nums[3::3]
    # Sort edge indices by weight: cheaper than building/sorting tuples.
    order = sorted(range(m), key=ws.__getitem__)
    parent = list(range(n))
    rank = bytearray(n)
    total = 0
    taken = 0
    need = n - 1
    for i in order:
        u = us[i]
        v = vs[i]
        if u == v:  # a loop never joins a spanning tree
            continue
        ru = u
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = v
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if rank[ru] < rank[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            if rank[ru] == rank[rv]:
                rank[ru] += 1
            total += ws[i]
            taken += 1
            if taken == need:
                return total
    return -1


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    ans = solve(data)
    out = "/output/" + name[:-2] + "out"
    with open(out, "w") as f:
        f.write(str(ans) + "\n")


if __name__ == "__main__":
    main()
