"""Real estate project manager: projects, tasks, budgets and deadlines (SQLite)."""
import argparse
import sqlite3
from datetime import date

SCHEMA = """
CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, address TEXT NOT NULL,
    budget REAL NOT NULL CHECK (budget >= 0));
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY,
    project_id INTEGER NOT NULL REFERENCES projects(id),
    title TEXT NOT NULL, due TEXT NOT NULL,
    cost REAL NOT NULL DEFAULT 0 CHECK (cost >= 0),
    done INTEGER NOT NULL DEFAULT 0);
"""


def connect(path):
    con = sqlite3.connect(path)
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript(SCHEMA)
    return con


def add_project(con, name, address, budget):
    with con:
        return con.execute("INSERT INTO projects (name, address, budget) VALUES (?, ?, ?)",
                           (name, address, budget)).lastrowid


def add_task(con, project_id, title, due, cost=0):
    date.fromisoformat(due)  # reject bad dates
    with con:
        return con.execute("INSERT INTO tasks (project_id, title, due, cost) VALUES (?, ?, ?, ?)",
                           (project_id, title, due, cost)).lastrowid


def complete_task(con, task_id):
    with con:
        if con.execute("UPDATE tasks SET done = 1 WHERE id = ?", (task_id,)).rowcount == 0:
            raise ValueError(f"No task with id {task_id}")


def report(con, today=None):
    """One row per project. Committed = cost of all its tasks."""
    today = today or date.today().isoformat()
    return con.execute("""
        SELECT p.id, p.name, p.budget,
               COALESCE(SUM(t.cost), 0),
               p.budget - COALESCE(SUM(t.cost), 0),
               COALESCE(SUM(t.done), 0), COUNT(t.id),
               COALESCE(SUM(t.done = 0 AND t.due < ?), 0)
        FROM projects p LEFT JOIN tasks t ON t.project_id = p.id
        GROUP BY p.id ORDER BY p.id""", (today,)).fetchall()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default="projects.db")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add-project")
    p.add_argument("name"); p.add_argument("address"); p.add_argument("budget", type=float)
    t = sub.add_parser("add-task")
    t.add_argument("project_id", type=int); t.add_argument("title")
    t.add_argument("due", help="YYYY-MM-DD"); t.add_argument("--cost", type=float, default=0)
    d = sub.add_parser("done"); d.add_argument("task_id", type=int)
    sub.add_parser("report")
    sub.add_parser("tasks")
    a = parser.parse_args(argv)

    con = connect(a.db)
    try:
        if a.cmd == "add-project":
            print("Project id:", add_project(con, a.name, a.address, a.budget))
        elif a.cmd == "add-task":
            print("Task id:", add_task(con, a.project_id, a.title, a.due, a.cost))
        elif a.cmd == "done":
            complete_task(con, a.task_id)
            print("Task completed")
        elif a.cmd == "tasks":
            for row in con.execute("SELECT id, project_id, title, due, cost, done FROM tasks ORDER BY due"):
                i, pid, title, due, cost, done = row
                print(f"[{'x' if done else ' '}] {i}: {title} (project {pid}, due {due}, ${cost:,.0f})")
        else:
            for i, name, budget, used, left, done, total, late in report(con):
                flag = "  OVER BUDGET" if left < 0 else ""
                print(f"{i}: {name} | budget ${budget:,.0f} | committed ${used:,.0f} | "
                      f"left ${left:,.0f} | tasks {done}/{total} | overdue {late}{flag}")
    except (ValueError, sqlite3.IntegrityError) as err:
        parser.error(str(err))
    finally:
        con.close()


if __name__ == "__main__":
    main()
