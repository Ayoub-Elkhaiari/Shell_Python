import os
import sys
import pathlib
import state

def do_cd(args):
    target = args[0] if args else str(state.HOME)
    try:
        new = state.expand_path(target)
        os.chdir(new)
        state.cwd = pathlib.Path.cwd()
    except Exception as e:
        print(f"cd: {e}")

def do_pwd(args):
    print(pathlib.Path.cwd())

def do_exit(args):
    print("Bye.")
    sys.exit(0)

def do_history(args):
    for i, cmd in enumerate(state.history, 1):
        print(f"{i}\t{cmd}")

def do_alias(args):
    if not args:
        for k,v in state.aliases.items():
            print(f"{k}='{v}'")
        return
    for item in args:
        if "=" in item:
            k,v = item.split("=",1)
            if v.startswith(("'", '"')) and v.endswith(("'", '"')):
                v = v[1:-1]
            state.aliases[k] = v
        else:
            print("alias usage: alias name='value'")

def do_unalias(args):
    for a in args:
        state.aliases.pop(a, None)

def do_setenv(args):
    if not args:
        for k,v in state.env.items():
            print(f"{k}={v}")
        return
    for item in args:
        if "=" in item:
            k,v = item.split("=",1)
            state.env[k] = v
            os.environ[k] = v
        else:
            print("set usage: set KEY=VALUE")

def do_jobs(args):
    to_remove = []
    for jid, proc in state.jobs.items():
        ret = proc.poll()
        status = "running" if ret is None else f"done (exit {ret})"
        print(f"[{jid}] pid {proc.pid} {status}")
        if ret is not None:
            to_remove.append(jid)
    for jid in to_remove:
        state.jobs.pop(jid, None)

def do_help(args):
    print("""pyshell builtins:
  cd [dir]        change directory
  pwd             print working directory
  history         show command history
  alias name='cmd' create alias
  unalias name    remove alias
  set KEY=VALUE   set environment variable
  jobs            list background jobs
  exit            quit
Also supports: piping |, redirection > >> <, background &.
File helpers: cp, mv, rm, mkdir, rmdir, cat, echo (implemented in Python).
""")

BUILTINS = {
    "cd": do_cd, "pwd": do_pwd, "exit": do_exit, "history": do_history,
    "alias": do_alias, "unalias": do_unalias, "set": do_setenv,
    "jobs": do_jobs, "help": do_help
}
