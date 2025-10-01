import shlex
import state

def parse_command(line):
    # Apply aliases (simple substitution at start of line)
    for a, val in state.aliases.items():
        if line.strip().startswith(a + " ") or line.strip() == a:
            line = line.replace(a, val, 1)
            break

    toks = shlex.split(line, posix=True)
    if not toks:
        return []

    segments = []
    cur = {"argv": [], "stdin": None, "stdout": None, "background": False}
    i = 0
    while i < len(toks):
        t = toks[i]
        if t == "|":
            segments.append(cur)
            cur = {"argv": [], "stdin": None, "stdout": None, "background": False}
        elif t in (">", ">>"):
            append = (t == ">>")
            i += 1
            cur["stdout"] = (toks[i], append)
        elif t == "<":
            i += 1
            cur["stdin"] = toks[i]
        elif t == "&":
            cur["background"] = True
        else:
            cur["argv"].append(t)
        i += 1
    segments.append(cur)
    return segments
