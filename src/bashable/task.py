import yaml


class Task:


    def __init__(self, task: dict):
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
    
    def resolve_global(self, global_dict:dict):
        '''
        Input: Global Variable dict, with global variables, command and workdir
        Local Variable over global var
        '''
        
        if not self.user and global_dict.user:
            self.user = global_dict.user
       
        self.variables = {**glabal_dict.variables, **self.variables}     
            

    
    def resolve_script(self)


if __name__ == "__main__":
    sample_yaml = """
    GLOBAL: 
        USER: sim
        VARIBLES: 
            OS: linux
            mouse: true
    TASK:
      - NAME: Sync Bashrc
        DESCRIPTION: Sync bashrc using rsync
        WORKDIR: /home/anvay
        VARIABLES:
          backup: true
          mode: verbose
        COMMAND: 
            - rsync -avh ~/.bashrc ./bashrc.bak
            - ls -l
            - pwd 
    """

    task_dict = yaml.safe_load(sample_yaml)
    task = Task(task_dict)
    print(repr(task))

    

