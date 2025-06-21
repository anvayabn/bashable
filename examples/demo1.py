import yaml
import os
from bashable.task import GlobalEnv, Task
from bashable.executor import Executor
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger("bashable-demo1")

def load_yaml(file): 
    with open(file, 'r') as f:  
        config = yaml.safe_load(f)
    return config

def main():
    


    file = "example_config1.yaml"
    # load yaml 
    config = load_yaml(file)
    #print(config)
    global_env = GlobalEnv(config.get("GLOBAL", {})) 
    print(f"GLOBAL ENV\n{global_env}")
    
    tasks = config.get("TASKS", [])
    for t in tasks: 
        ta = Task(t)
        ta.resolve_global(global_env)
        print(ta)
        print("++++++++++++++EXECUTING++++++++++++\n")
        
        e = Executor(ta, logger)
        e.run() 
        
if __name__ == "__main__": 
    main()
