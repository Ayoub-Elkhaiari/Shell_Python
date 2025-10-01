import os
import pathlib
from collections import deque

# Global state
HOME = pathlib.Path.home()
cwd = pathlib.Path.cwd()
env = os.environ.copy()
aliases = {}
history = deque(maxlen=500)
jobs = {}  # job_id -> subprocess.Popen
next_job_id = 1
PROMPT = "pyshell> "

def expand_path(p):
    return pathlib.Path(os.path.expanduser(os.path.expandvars(p)))
