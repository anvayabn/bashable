import yaml
from string import Template

class GlobalEnv:
    
    def __init__(self, global_map):
        
        if "USER" in global_map and global_map["USER"]:
            self.user = global_map["USER"]
        else: 
            raise ValueError("Global User is required")
        
        self.workdir = global_map.get("WORKDIR", "") 
        self.variables = global_map.get("VARIABLES", {})
    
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

        self.cmd = []
        if "COMMAND" in task:
            self.cmd.append(task["COMMAND"])
        elif "COMMANDS" in task:
            self.cmd.append(task["COMMANDS"])
        elif "SCRIPT" in task:
            self.cmd.append(task["SCRIPT"])
        else:
            raise ValueError("Please define COMMAND / COMMANDS / SCRIPT")

        if not self.cmd:
            raise ValueError("Command list is empty")

    def __repr__(self):
        return (
            f"Task(name={self.name!r}, description={self.description!r}, "
            f"user={self.user!r}, workdir={self.workdir!r}, "
            f"variables={self.variables!r}, commands={self.cmd!r})"
        )   
   
    def __str__(self):
         return (
            f"Task:"
            f"Name: {self.name}"
            f",Description: {self.description}"
            f",User: {self.user}"
            f",Workdir: {self.workdir}"
            f",Variables: {self.variables}"
            f",Commands: {self.cmd}"
        )
    
    def resolve_global(self, global_dict: GlobalEnv):
        '''
        Input: Global Variable dict, with global variables, command and workdir
        Local Variable over global var
        '''
        
        if not self.user and global_dict.user:
            self.user = global_dict.user
       
        self.variables = {**global_dict.variables, **self.variables}     
        self.resolve_vars()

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
    
    # TO-DO: Prepare commands or script to execute
    # Jinja would be great I guess ? 
    # Can use templates as well
     
    #def resolve_script(self)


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
            - "rsync -avh ~/.bashrc ./bashrc.bak"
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

    

