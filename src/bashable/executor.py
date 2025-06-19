import subprocess
import os 
from .task import GlobalEnv, Task
import logging
import pwd
import shlex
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
            self.run_cmd(user, cwd, self.task.cmd)    
        elif self.task.script_content: 
            self.run_script(user, cwd, self.task.script_content)
     
    @staticmethod
    def run_cmd(user, workdir, commands):
        
        current_user = pwd.getpwuid(os.getuid()).pw_name
            
        for cmd in commands: 
            args = shlex.split(cmd)
            if user != current_user: 
               args = ["sudo", "-u", user] + args
       
            process = subprocess.Popen(args,executable="/bin/bash",cwd=workdir,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        
        stdout, stderr = process.communicate()
        if process.returncode != 0:
             logging.error(f"Command failed: {stderr}")
        else:
            logging.info(f"Output: {stdout}")
    
    @staticmethod    
    def run_script(user, workdir, script_content): 
         current_user = pwd.getpwuid(os.getuid()).pw_name
        
         with tempfile.NamedTemporaryFile(mode="w+",suffix=".sh",prefix="task_",dir=workdir,delete=True) as tmp:
            tmp.write(script_content)
            tmp.seek(0)
            script_path = os.path.abspath(tmp.name)
            
            args = [script_path]
            if user != current_user:
                args = ["sudo" , "-u", user] + args

            
            process = subprocess.Popen(args,executable="/bin/bash",cwd=workdir,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
            stdout, stderr = process.communicate()
            if process.returncode != 0:
                logging.error(f"Command failed: {stderr}")
            else:
                logging.info(f"Output: {stdout}") 
        
        
                 
    
