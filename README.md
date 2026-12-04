# BabsonAI Project Dashboard

## The Plan

BabsonAI Labs project managers and team leads will use this dashboard to understand workloads, open tasks, project spending, and upcoming deadlines. The dashboard will let them choose a project status or category and optionally type a request such as “show active LLM projects with overdue tasks.” They will see a filtered project table, a workload or task chart, and a short explanation of the result.

The existing BabsonAI Labs database will provide the `projects`, `people`, `assignments`, `tasks`, and `expenses` tables. The real-data table will be `holidays`, loaded by a Python script from the public [Nager.Date public holidays API](https://date.nager.at/Api), so the app can flag due dates that fall on US holidays. The source is not entered by hand.

The SQL answer will come primarily from `tasks` joined to `projects` by `project_id`, and to `people` by `assigned_to`, so the interface can show each task with its project and assignee. It will also join `tasks` to `holidays` on `due_date` to mark tasks due on public holidays.

The AI step will send the user's sentence to an OpenRouter model and ask for structured filters: project status, project category, and due-date condition. The model's structured result will become values passed to parameterized SQL queries instead of being sent directly to SQL. This makes a plain-English request useful without requiring project managers to know the database.

## How to use it

1. Open this folder in a terminal.
2. `uv sync`
3. `uv run marimo run <your-notebook>.py`, with the path to your notebook in place of `<your-notebook>.py`, angle brackets included.
