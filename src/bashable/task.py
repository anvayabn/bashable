import yaml
from string import Template
import os

class GlobalEnv:
    
    def __init__(self, global_map):
        
        variables = global_map.get("VARIABLES", {}) or {}
        user = global_map.get("USER") or variables.get("USER")
        if user:
            self.user = user
        else:
            raise ValueError("Global User is required")
        
        self.workdir = global_map.get("WORKDIR", "")
        self.variables = variables
    
    def __repr__(self):
        return (
            f"Global(user={self.user!r},workdir:{self.workdir!r},variables={self.variables!r})"
        )   
   
    def __str__(self):
         return (
            f"Global:"
            f" User: {self.user}"
            f",Workdir: {self.workdir}"
            f",Variables: {self.variables}"
        )   
        

class Task:


    def __init__(self, task):
        '''
        Task class - holds all information regarding a task
        Input : Task Config - Dictionary obtained from config yaml

        NAME - Required
        DESCRIPTION - Required
        USER - Optional
        WORKDIR - Optional
        VARIABLES - Optional dict
        One of COMMAND / COMMANDS / SCRIPT - Required
        '''

        if "NAME" in task and task["NAME"]:
            self.name = task["NAME"]
        else:
            raise ValueError("Task NAME is required")

        if "DESCRIPTION" in task and task["DESCRIPTION"]:
            self.description = task["DESCRIPTION"]
        else:
            raise ValueError("Task DESCRIPTION is required")

        self.user = task.get("USER", "")
        self.workdir = task.get("WORKDIR", "")

        self.variables = {}
        task_variables = task.get("VARIABLES", {})
        self.variables.update(task_variables)

        self.ignore_errors = bool(task.get("IGNORE_ERRORS", False))

        self.cmd = []
        self.script = ""
        self.is_script = False
        if task.get("COMMANDS"):
            self.cmd.extend(task["COMMANDS"])
        elif task.get("COMMAND"):
            command = task["COMMAND"]
            self.cmd.extend(command if isinstance(command, list) else [command])
        elif "SCRIPT" in task:
            self.script = task["SCRIPT"]
            self.is_script = True
            self.script_content = ""
        else:
            raise ValueError("Please define COMMAND / COMMANDS / SCRIPT")

        if not self.cmd and not self.is_script:
            raise ValueError("Command list is empty")

    def __repr__(self):
        
        base =  (
            f"Task(name={self.name!r}, description={self.description!r}, "
            f"user={self.user!r}, workdir={self.workdir!r}, "
            f"variables={self.variables!r}"
        )
        if self.script: 
            base += f", script={self.script!r})"
        else:
            base += f", command={self.cmd!r})"   
        return base

    def __str__(self):
        base = (
            f"Task:"
            f"Name: {self.name}"
            f", Description: {self.description}"
            f", User: {self.user}"
            f", Workdir: {self.workdir}"
            f", Variables: {self.variables}"
            f", Commands: {self.cmd}"
        )
        if self.script:
            base += f", Script: {self.script}"
        return base 
    
    def resolve_global(self, global_dict: GlobalEnv):
        '''
        Input: Global Variable dict, with global variables, command and workdir
        Local Variable over global var
        '''
        
        if not self.user and global_dict.user:
            self.user = global_dict.user

        if not self.workdir and global_dict.workdir:
            self.workdir = global_dict.workdir
       
        self.variables = {**global_dict.variables, **self.variables}     
        self.resolve_vars()
        self.resolve_commands()

    def resolve_vars(self): 
        for k,v in self.variables.items():
            self.variables[k] = self.__resolve_vars(v, self.variables)  
                        
    @staticmethod
    def __resolve_vars(value, all_vars): 
        prev = None
        current = value
        while prev != current: 
            prev = current
            current = Template(current).safe_substitute(all_vars)
        return current
    
    
    def resolve_commands(self):
        """
        If a script file is specified, load it and substitute variables inside.
        If commands are specified, substitute variables into each command.
        """
        if self.cmd:
            for i, command in enumerate(self.cmd):
                self.cmd[i] = Template(command).safe_substitute(self.variables)

        elif self.is_script and self.script:
            if not os.path.isfile(self.script):
                raise FileNotFoundError(f"Script file '{self.script}' not found.")

            with open(self.script, "r") as f:
                content = f.read()

            rendered_content = Template(content).safe_substitute(self.variables)
            self.script_content = rendered_content
          
                
if __name__ == "__main__":
    sample_yaml = """
    GLOBAL: 
        USER: "sim"
        VARIABLES: 
            OS: "linux"
            mouse: "true"
    TASKS:
      - NAME: "Sync Bashrc"
        DESCRIPTION: "Sync bashrc using rsync"
        WORKDIR: "/home/anvay"
        VARIABLES:
          backup: ${OS}
          mode: ${mouse}
        COMMANDS: 
            - "rsync -avh ~/.${OS} ./${mouse}.bak"
            - "ls -l"
            - "pwd" 
    """
    
    full_yaml = yaml.safe_load(sample_yaml)
    global_dict = full_yaml.get('GLOBAL', {})
    #print(global_dict)
    glo = GlobalEnv(global_dict)
    print(glo)
    tasks = full_yaml.get('TASKS', [])
    for task_dict in tasks:
        task = Task(task_dict)
        task.resolve_global(glo)
        print(repr(task))

    

