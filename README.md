# 🐚 bashable

**bashable** is a Python module that lets you define and run Bash-based tasks using YAML. You can customize environment variables, switch users, set working directories, and execute either inline commands or external scripts — all from a clean, declarative config format.

---

## 📦 Features

- Define tasks with `COMMAND`, `COMMANDS`, or `SCRIPT`
- Global and task-specific variables
- Recursive variable substitution using `${VAR}` syntax
- Support for running as different users (`sudo -u`)
- Set working directories per task
- Script templating using Python’s `string.Template`
- Fail-fast: a non-zero exit raises `TaskFailed` and stops the task
- Opt out per task with `IGNORE_ERRORS: true`

---

## Task schema

| Key | Required | Notes |
|---|---|---|
| `NAME` | yes | |
| `DESCRIPTION` | yes | |
| `COMMAND` | one of | A single command, or a list |
| `COMMANDS` | one of | A list of commands |
| `SCRIPT` | one of | Path to a script file. Variables are substituted inside it. |
| `USER` | no | Falls back to `GLOBAL.USER` |
| `WORKDIR` | no | Falls back to `GLOBAL.WORKDIR` |
| `VARIABLES` | no | Merged over `GLOBAL.VARIABLES` |
| `IGNORE_ERRORS` | no | `true` lets the task continue after a failed command |

`GLOBAL.USER` is required. bashable also accepts it as `GLOBAL.VARIABLES.USER`.

---

## Run the tests

```bash
python -m unittest discover -s tests -v
```

--

## Get Started

- Setup Python Virtual Env

```bash
chmod +x setup_env

activate_venv

pip install -e . 
```

- Run demo1.py 

```bash 
 python3 demo1.py 
```
