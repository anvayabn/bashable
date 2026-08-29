import subprocess
import os
from .task import GlobalEnv, Task
import logging
import pwd
import stat
import tempfile


class TaskFailed(RuntimeError):
    """Raised when a command in a task exits with a non-zero return code."""

class Executor: 

    def __init__(self, Task, Logger=None):
        self.task =  Task
        self.status = False
        self.logger = Logger or logging.getLogger(__name__)

    def run(self):
        self.logger.info(f"Executing Task: {self.task.name}")
        self.logger.info(f"Description:{self.task.description} ")
        
        user = self.task.user
        cwd = self.task.workdir
        self.logger.info(f"Executing Task as User:{user} on CWD:{cwd}")
        
        ignore_errors = getattr(self.task, "ignore_errors", False)

        if not self.task.is_script:
            self.run_cmd(user, cwd, self.task.cmd, self.logger, ignore_errors)
        elif self.task.script_content:
            self.run_script(user, cwd, self.task.script_content, self.logger, ignore_errors)

        self.status = True
        return self.status

    @staticmethod
    def _check(returncode, cmd, stderr, logger, ignore_errors):
        """Log a failure. Raise unless the task opted out with IGNORE_ERRORS."""
        message = f"Command failed (exit {returncode}): {cmd}"
        logger.error(f"{message}\n{stderr}")
        if not ignore_errors:
            raise TaskFailed(f"{message}\n{stderr}")
     
    @staticmethod
    def run_cmd(user, workdir, commands, logger, ignore_errors=False):

        current_user = pwd.getpwuid(os.getuid()).pw_name

        for cmd in commands:
            if user != current_user:
               logger.info(f"Change user privilages; CurrentUser:{current_user}")
               cmd = f"sudo -u {user} " + cmd
            logger.debug(f"CMD: {cmd}")
            process = subprocess.Popen(cmd,shell=True,executable="/bin/bash",cwd=workdir or None,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)

            stdout, stderr = process.communicate()
            if process.returncode != 0:
                Executor._check(process.returncode, cmd, stderr, logger, ignore_errors)
            else:
                logger.info(f"Output: {stdout}")
    
    @staticmethod
    def run_script(user, workdir, script_content, logger, ignore_errors=False):
         current_user = pwd.getpwuid(os.getuid()).pw_name

         with tempfile.NamedTemporaryFile(mode="w+",suffix=".sh",prefix="task_",dir=workdir or None,delete=True) as tmp:
            tmp.write(script_content)
            tmp.flush()
            script_path = os.path.abspath(tmp.name)
            os.chmod(script_path, stat.S_IRWXU)

            cmd = f"bash {script_path}"
            if user != current_user:
                cmd = f"sudo -u {user} " + cmd

            process = subprocess.Popen(cmd,shell=True,executable="/bin/bash",cwd=workdir or None,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
            stdout, stderr = process.communicate()
            if process.returncode != 0:
                Executor._check(process.returncode, cmd, stderr, logger, ignore_errors)
            else:
                logger.info(f"Output: {stdout}") 
        
        
                 
    
