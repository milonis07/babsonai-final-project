# BabsonAI Project Dashboard

## The Plan

BabsonAI Labs project managers and team leads will use this dashboard to understand workloads, open tasks, project spending, and upcoming deadlines. The dashboard will let them choose a project status or category and optionally type a request such as “show active LLM projects with overdue tasks.” They will see a filtered project table, a workload or task chart, and a short explanation of the result.

The existing BabsonAI Labs database will provide the `projects`, `people`, `assignments`, `tasks`, and `expenses` tables. The real-data table is `holidays`, loaded by `db/download_holidays.py` from the public [Nager.Date public holidays API](https://date.nager.at/api/v3/PublicHolidays/2026/US) on 2026-12-09, so the app can flag due dates that fall on US holidays. The source is not entered by hand.

The SQL answer will come primarily from `tasks` joined to `projects` by `project_id`, and to `people` by `assigned_to`, so the interface can show each task with its project and assignee. It will also join `tasks` to `holidays` on `due_date` to mark tasks due on public holidays.

The AI step will send the user's sentence to an OpenRouter model and ask for structured filters: project status, project category, and due-date condition. The model's structured result will become values passed to parameterized SQL queries instead of being sent directly to SQL. This makes a plain-English request useful without requiring project managers to know the database.

## How to use it

Live product: https://babsonai-final-project.onrender.com/

Walkthrough video: Link to be added before submission.

1. Open this folder in a terminal.
2. Run `uv sync`.
3. Run `uv run python db/download_holidays.py` to refresh the real US holiday table.
4. Run `uv run python db/build.py` to rebuild `db/database.duckdb`.
5. Run `uv run marimo run app.py --host 0.0.0.0 --port 2718 --headless`.

Choose a project status, project category, and task condition. You can also type a request and select "Apply AI request". The app is for project managers and team leads who need to review workloads, open tasks, due dates, and public holidays without writing SQL.

Set `OPENROUTER_API_KEY` in a local `.env` file or in the Render environment settings to enable the AI step. Never commit the key.

## The person who tried it

This section is pending final external testing. The tester will be a person outside this course who works in or regularly interacts with project management. The trial will record whether they chose a status/category, tried an overdue-task filter, used the AI request, and understood the resulting table and chart. Their exact role, actions, and request will be added after the test.

## How I know these numbers are right

With no filters selected, the app's final task answer contains 294 rows. The [answer check in `app.py`](app.py#L420-L463) runs the same SQL, counts `verification_rows.height`, and then uses a Python `for` loop to count every returned row. The SQL count and Python loop both return 294, so they agree.

The [join check in `app.py`](app.py#L380-L410) starts with 294 rows from `tasks`. It joins `projects` by `project_id`, joins `people` by `assigned_to`, and left-joins a deduplicated `holidays` table by due date. With no filters, the join also returns 294 rows.

Each row in the final answer means one task, joined to its project and optional assignee, with its due date, completion date, and matching US holiday name.

## The SQL join and the AI step

The [task SQL join](app.py#L254-L289) in `task_sql` joins `tasks.project_id` to `projects.project_id`, left-joins `tasks.assigned_to` to `people.person_id`, and left-joins `tasks.due_date` to a deduplicated `holidays.date`. It returns the task, project, assignee, completion date, and matching holiday. User choices are appended to SQL as `?` parameters, not written directly into SQL text.

The [AI step](app.py#L88-L220) sends the user's sentence to OpenRouter and asks for only three structured values: status, category, and due condition. The app validates those values before applying SQL filters. This lets a project manager describe a request in ordinary language. If the key is missing or the model response is invalid, manual dropdown filters remain available.

## Going further

The product integrates a public US-holiday API beside the BabsonAI Labs database. It compares task due dates with holiday dates and shows a holiday name for matching dates.
