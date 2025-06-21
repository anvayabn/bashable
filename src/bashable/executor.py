import subprocess
import os 
from .task import GlobalEnv, Task
import logging
import pwd
import tempfile

class Executor: 

    def __init__(self, Task, Logger=None):
        self.task =  Task
        self.status = False
        self.logger = Logger

    def run(self):
        self.logger.info(f"Executing Task: {self.task.name}")
        self.logger.info(f"Description:{self.task.description} ")
        
        user = self.task.user
        cwd = self.task.workdir
        self.logger.info(f"Executing Task as User:{user} on CWD:{cwd}")
        
        if not self.task.is_script: 
            self.run_cmd(user, cwd, self.task.cmd, self.logger)    
        elif self.task.script_content: 
            self.run_script(user, cwd, self.task.script_content, self.logger)
     
    @staticmethod
    def run_cmd(user, workdir, commands, logger):
        
        current_user = pwd.getpwuid(os.getuid()).pw_name
            
        for cmd in commands: 
            if user != current_user:
               logger.info(f"Change user privilages; CurrentUser:{current_user}")
               cmd = f"sudo -u {user}" + cmd
            logger.debug(f"CMD: {cmd}") 
            process = subprocess.Popen(cmd,shell=True,executable="/bin/bash",cwd=workdir,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        
            stdout, stderr = process.communicate()
            if process.returncode != 0:
                logger.error(f"Command failed: {stderr}")
            else:
                logger.info(f"Output: {stdout}")
    
    @staticmethod    
    def run_script(user, workdir, script_content, logger): 
         current_user = pwd.getpwuid(os.getuid()).pw_name
        
         with tempfile.NamedTemporaryFile(mode="w+",suffix=".sh",prefix="task_",dir=workdir,delete=True) as tmp:
            tmp.write(script_content)
            tmp.seek(0)
            script_path = os.path.abspath(tmp.name)
            
            cmd = script_path
            if user != current_user:
                cmd = f"sudo -u {user}" + cmd

            
            process = subprocess.Popen(cmd,shell=True,executable="/bin/bash",cwd=workdir,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
            stdout, stderr = process.communicate()
            if process.returncode != 0:
                logger.error(f"Command failed: {stderr}")
            else:
                logger.info(f"Output: {stdout}") 
        
        
                 
    
