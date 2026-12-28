# python-property-manager-

# Real Estate Project Manager

A command-line tool for tracking renovation and development projects: tasks, budgets and deadlines.

Requires Python 3.8+. No packages to install.

## Features
- Add projects and tasks
- Mark tasks complete and list them by due date
- Report committed cost, remaining budget, progress and overdue tasks

## Usage
```bash
python property_manager.py add-project "Oak Street Renovation" "12 Oak St" 50000
python property_manager.py add-task 1 "Replace roof" 2027-02-15 --cost 14000
python property_manager.py tasks
python property_manager.py done 1
python property_manager.py report
```
Data is saved in `projects.db`.

## Test
```bash
python -m unittest
```


