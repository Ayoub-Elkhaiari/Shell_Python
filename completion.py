import os
import pathlib
import readline
import builtins_, state, pycommands

def completer(text, state_idx):
    options = []

    for w in list(builtins_.BUILTINS.keys()) + list(pycommands.PYCOMMANDS.keys()) + list(state.aliases.keys()):
        if w.startswith(text):
            options.append(w)

    try:
        p = pathlib.Path(text) if os.path.exists(text) else pathlib.Path(os.path.dirname(text) or ".")
        pref = os.path.basename(text)
        for entry in p.iterdir() if p.exists() else []:
            if entry.name.startswith(pref):
                options.append(entry.name + ("/" if entry.is_dir() else ""))
    except Exception:
        pass

    options = sorted(set(options))
    return options[state_idx] if state_idx < len(options) else None

def setup_completion():
    try:
        readline.set_completer(completer)
        readline.parse_and_bind("tab: complete")
    except Exception:
        pass
