import shutil
import sys
import state

def py_cp(args):
    if len(args) < 2:
        print("cp source... dest")
        return
    *sources, dest = args
    dest_path = state.expand_path(dest)
    try:
        if len(sources) > 1 and not dest_path.exists():
            print("cp: destination does not exist for multiple sources")
            return
        for s in sources:
            s_path = state.expand_path(s)
            if s_path.is_dir():
                shutil.copytree(s_path, dest_path / s_path.name)
            else:
                if dest_path.is_dir():
                    shutil.copy2(s_path, dest_path / s_path.name)
                else:
                    shutil.copy2(s_path, dest_path)
    except Exception as e:
        print("cp:", e)

def py_mv(args):
    if len(args) < 2:
        print("mv source... dest")
        return
    *sources, dest = args
    dest_path = state.expand_path(dest)
    try:
        if len(sources) > 1 and not dest_path.exists():
            print("mv: destination does not exist for multiple sources")
            return
        for s in sources:
            s_path = state.expand_path(s)
            if dest_path.is_dir():
                shutil.move(str(s_path), str(dest_path / s_path.name))
            else:
                shutil.move(str(s_path), str(dest_path))
    except Exception as e:
        print("mv:", e)

def py_rm(args):
    if not args:
        print("rm target")
        return
    for t in args:
        p = state.expand_path(t)
        try:
            if p.is_dir():
                shutil.rmtree(p)
            else:
                p.unlink()
        except Exception as e:
            print("rm:", e)

def py_mkdir(args):
    for d in args:
        p = state.expand_path(d)
        try:
            p.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            print("mkdir:", e)

def py_rmdir(args):
    for d in args:
        p = state.expand_path(d)
        try:
            p.rmdir()
        except Exception as e:
            print("rmdir:", e)

def py_cat(args, out_stream=sys.stdout):
    for f in args:
        p = state.expand_path(f)
        try:
            with p.open("rb") as fh:
                data = fh.read()
                out_stream.buffer.write(data) if hasattr(out_stream, "buffer") else out_stream.write(data.decode(errors="replace"))
        except Exception as e:
            print("cat:", e)

def py_echo(args, out_stream=sys.stdout):
    out_stream.write(" ".join(args) + "\n")

PYCOMMANDS = {
    "cp": py_cp,
    "mv": py_mv,
    "rm": py_rm,
    "mkdir": py_mkdir,
    "rmdir": py_rmdir,
    "cat": py_cat,
    "echo": py_echo
}
