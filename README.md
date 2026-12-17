# BabsonAI Project Dashboard

## The Plan

BabsonAI Labs project managers and team leads will use this dashboard to understand workloads, open tasks, project spending, and upcoming deadlines. The dashboard will let them choose a project status or category and optionally type a request such as “show active LLM projects with overdue tasks.” They will see a filtered project table, a workload or task chart, and a short explanation of the result.

The existing BabsonAI Labs database will provide the `projects`, `people`, `assignments`, `tasks`, and `expenses` tables. The real-data table is `holidays`, loaded by `db/download_holidays.py` from the public [Nager.Date public holidays API](https://date.nager.at/api/v3/PublicHolidays/2026/US) on 2026-12-09, so the app can flag due dates that fall on US holidays. The source is not entered by hand.

The SQL answer will come primarily from `tasks` joined to `projects` by `project_id`, and to `people` by `assigned_to`, so the interface can show each task with its project and assignee. It will also join `tasks` to `holidays` on `due_date` to mark tasks due on public holidays.

The AI step will send the user's sentence to an OpenRouter model and ask for structured filters: project status, project category, due-date condition, and assignment condition. The model's structured result will become values passed to parameterized SQL queries instead of being sent directly to SQL. This makes a plain-English request useful without requiring project managers to know the database.

## How to use it

Live product: https://babsonai-final-project.onrender.com/

Walkthrough video: Link to be added before submission.

Open the live link in a browser to use the product without installing anything. To run it on your computer instead:

1. Open the repository folder in a terminal.
2. Run `uv sync`.
3. Run `uv run python db/download_holidays.py` to download the US holiday source file.
4. Run `uv run python db/build.py` to rebuild `db/database.duckdb` from the CSV files.
5. Run `uv run marimo run app.py --host 127.0.0.1 --port 2718 --headless`, then open the local address printed in the terminal.

### Filter manually

In **Manual filters**, choose a project status (`all`, `active`, `planned`, `paused`, or `done`), a category (`all`, `LLM app`, `data pipeline`, or `internal tool`), a task condition (`all`, `open`, `overdue`, or `holiday`), and an assignment condition (`all`, `assigned`, or `unassigned`). `Open` means the task has no completion date. `Overdue` means it is still open and its due date is before November 8, 2026, the database's as-of date. `Holiday` means the task's due date matches a US public holiday in the `holidays` table. `Unassigned` finds tasks without a person assigned. Each choice filters the chart and task table. Select **Clear filters** to return the results to the unfiltered answer.

### Ask with AI

Click one of the example requests to send it to OpenRouter and apply the returned filters immediately. For your own request, type a sentence in the text box and select **Apply AI request**. Example requests include active LLM projects with overdue tasks, paused projects, open tasks in data pipeline projects, tasks due on US holidays, and active projects with unassigned tasks. The AI translates the sentence into a status, category, task condition, and assignment condition; the app checks those values and uses them as SQL filters. **Return to manual filters** stops using the AI result and uses the dropdown choices again. If AI is unavailable, the status message explains why and manual filters still work.

### Read the results

The **Matching tasks by project** chart compares task counts across up to eight projects; hover over a bar to see its exact count. **Tasks due by month** shows all matching tasks grouped by due month and split into open and completed, so it is not limited by the table's display cap. The summary cards and **Task completion status** chart describe the task rows shown in the table, which displays at most 200 rows. Use the table's search, sort, and pagination controls to inspect those rows. On narrower screens, scroll the table horizontally to see its remaining columns. One row represents one task, with its project, optional assignee, due and completion dates, and a holiday name when its due date matches the holiday table. If no tasks match, the charts show an empty-state message and the result table is empty.

The join and answer checks appear below the results. They show how many task rows remain after joining and filtering, and compare the final SQL answer count with a Python loop.

Set `OPENROUTER_API_KEY` in a local `.env` file or in the Render environment settings to enable the AI step. Never commit the key.

## The person who tried it

My friend tested the dashboard by looking for tasks associated with active projects. They asked whether the dashboard could help identify tasks that were overdue or had not been assigned to anyone. They pointed out that missing assignees were not immediately clear.

After their feedback, I changed the task table to display missing assignees as **Unassigned**, added an **Assignment** filter with `all`, `assigned`, and `unassigned` choices, and added an AI example for active projects with unassigned tasks. The assignment filter now works together with project status, so a user can narrow the result to active projects and unassigned tasks. The app returned 10 such task rows in the current data. See the [assignment filter and display change](app.py#L43-L75) and the [AI filter handling](app.py#L128-L233).

The course requires a tester outside the course. I have recorded this as my friend’s test, but have not stated their role or course status because I have not confirmed those details.

## How I know these numbers are right

With no filters selected, the app's final task answer contains 294 rows. The [answer check in `app.py`](app.py#L457-L504) runs the same SQL, counts `verification_rows.height`, and then uses a Python `for` loop to count every returned row. The SQL count and Python loop both return 294, so they agree.

The [join check in `app.py`](app.py#L380-L410) starts with 294 rows from `tasks`. It joins `projects` by `project_id`, joins `people` by `assigned_to`, and left-joins a deduplicated `holidays` table by due date. With no filters, the join also returns 294 rows.

Each row in the final answer means one task, joined to its project and optional assignee, with its due date, completion date, and matching US holiday name.

## The SQL join and the AI step

The [task SQL join](app.py#L273-L315) in `task_sql` joins `tasks.project_id` to `projects.project_id`, left-joins `tasks.assigned_to` to `people.person_id`, and left-joins `tasks.due_date` to a deduplicated `holidays.date`. It returns the task, project, assignee, completion date, and matching holiday. User choices are appended to SQL as `?` parameters, not written directly into SQL text.

The [AI step](app.py#L128-L220) sends the user's sentence to OpenRouter and asks for structured values: status, category, due condition, and assignment condition. The app validates those values before applying SQL filters. This lets a project manager describe a request in ordinary language. If the key is missing or the model response is invalid, manual dropdown filters remain available.

## The verification question

The AI interpreted “Show active LLM projects with overdue tasks” as `active` status, `LLM app` category, and `overdue` tasks. I kept that result unchanged because those filters match the request. To verify it, I checked the database: there are 0 active LLM projects before joining to tasks, and 0 overdue open tasks after joining and applying the filters. The empty result is consistent with the data, not a failed query. The [AI interpretation cell](app.py#L122-L177) produces and validates the three filters; the [task query cell](app.py#L257-L294) applies them to the joined answer.

## Going further

I went further by making the public US-holiday table useful in the product: a user can filter for tasks due on a holiday manually or ask the AI for “tasks due on US holidays.” The SQL left-joins each task to the holiday table by due date, shows the matching holiday name in the task table, and filters the chart and table to matching tasks. The holiday table can contain repeated records for a date, so the join groups holidays by date and selects one name before joining; this keeps one task from becoming multiple result rows. In this dataset, 294 tasks are present before the join, and 17 tasks have due dates that match US holidays.
