from os import environ, listdir

# Single-byte strings indexed by byte value, so a run flush is one
# multiplication of a ready-made bytes object instead of a fresh
# bytes([letter]) construction per pair.
SINGLE = [bytes([i]) for i in range(256)]

# Digit values indexed by byte value: DIGIT[ch] is ch - 48 without the
# subtraction in the inner loop.
DIGIT = [i - 48 for i in range(256)]


def decode(d):
    """Decode one run-length line (without its trailing LF) to bytes.

    A single pass over the raw bytes: a byte above '9' is a letter and
    flushes the pending run, any other byte is a digit and extends the
    pending count. Locally this beat translate+split with int() counts,
    map(mul, ...) over split counts, pre-rendered run blocks, and a
    parts-list join on every distribution the rules describe (mostly
    ones, one digit, two digits, small counts, and both public
    practice lines). An append-the-single-letter special case for
    count 1 won only on the mostly-ones distribution and lost on all
    the others, and sampling the head of the line to choose between
    the two loops cost more than it saved, so the plain loop stands.
    The answer's trailing LF is appended here so the caller writes
    the result in one call.
    """
    out = bytearray()
    ext = out.extend
    single = SINGLE
    digit = DIGIT
    letter = 97
    cnt = 0
    for ch in d:
        if ch > 57:
            if cnt:
                ext(single[letter] * cnt)
                cnt = 0
            letter = ch
        else:
            cnt = cnt * 10 + digit[ch]
    ext(single[letter] * cnt)
    out.append(10)
    return out


def main():
    in_dir = environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = listdir(in_dir)[0]
    with open(in_dir + "/" + name, "rb") as fh:
        d = fh.read()
    # The line ends with exactly one LF; drop it so the scan sees only
    # letters and digits (an LF byte would read as a digit otherwise).
    out = decode(d[:-1])
    stem = name.rsplit(".", 1)[0] if "." in name else name
    with open(out_dir + "/" + stem + ".out", "wb") as fh:
        fh.write(out)


main()
