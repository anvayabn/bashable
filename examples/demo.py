# examples/demo.py

import logging
from bashable.task import Task, GlobalEnv
from bashable.executor import Executor

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("bashable-demo")

# Sample YAML-like input
task_config = {
    "NAME": "Dummy Task",
    "DESCRIPTION": "Does nothing useful",
    "USER": "",  # run as current user
    "WORKDIR": "/home/anvayabn",
    "VARIABLES": {
        "FOO": "hello",
        "BAR": "world"
    },
    "COMMANDS": [
        "echo ${FOO}",
        "echo ${BAR}",
        "ls -l"
    ]
}

global_config = {
    "USER": "anvayabn",
    "WORKDIR": "/tmp",
    "VARIABLES": {
        "FOO": "global-foo",
        "BAZ": "global-baz"
    }
}

g = GlobalEnv(global_config)
t = Task(task_config)
t.resolve_global(g)

executor = Executor(t, Logger=logger)
executor.run()

