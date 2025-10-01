import os, sys, subprocess

import subprocess
import state
import builtins_
import pycommands


def run_pipeline(segments):
    procs = []
    prev_stdout = None

    for idx, seg in enumerate(segments):
        if not seg["argv"]:
            continue
        argv = [os.path.expandvars(a) for a in seg["argv"]]
        cmd0 = os.path.basename(argv[0])

        stdin = None
        if seg["stdin"]:
            stdin = open(state.expand_path(seg["stdin"]), "rb")
        elif prev_stdout:
            stdin = prev_stdout

        stdout = subprocess.PIPE if idx < len(segments)-1 else None
        if seg["stdout"] is not None:
            filename, append = seg["stdout"]
            mode = "ab" if append else "wb"
            stdout = open(state.expand_path(filename), mode)

        # Builtins
        if len(segments) == 1 and cmd0 in builtins.BUILTINS:
            builtins.BUILTINS[cmd0](argv[1:])
            if stdin: stdin.close()
            if stdout and hasattr(stdout, "close"): stdout.close()
            return

        # Python-implemented file commands
        if len(segments) == 1 and cmd0 in pycommands.PYCOMMANDS:
            func = pycommands.PYCOMMANDS[cmd0]
            if cmd0 in ("cat","echo") and seg["stdout"]:
                f, append = seg["stdout"]
                mode = "ab" if append else "wb"
                with open(state.expand_path(f), mode) as out_f:
                    func(argv[1:], out_stream=out_f)
            else:
                func(argv[1:])
            if stdin: stdin.close()
            return

        # External commands
        try:
            proc = subprocess.Popen(argv, stdin=stdin, stdout=stdout,
                                    stderr=subprocess.PIPE, env=state.env, cwd=str(state.cwd))
            procs.append((proc, stdin, stdout, seg["background"]))
        except FileNotFoundError:
            print(f"{argv[0]}: command not found")
            if stdin: stdin.close()
            if stdout and hasattr(stdout, "close"): stdout.close()
            return

        prev_stdout = procs[-1][0].stdout if stdout == subprocess.PIPE else None

    # Wait for processes
    for proc, sin, sout, background in procs:
        if background:
            jid = state.next_job_id
            state.next_job_id += 1
            state.jobs[jid] = proc
            print(f"[{jid}] {proc.pid}")
        else:
            out, err = proc.communicate()
            if out: sys.stdout.buffer.write(out)
            if err: sys.stderr.buffer.write(err)
        if sin and sin is not sys.stdin:
            sin.close()
        if sout and sout is not sys.stdout:
            sout.close()
