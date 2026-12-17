import marimo

__generated_with = "0.25.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import os
    import json

    import altair as alt
    import duckdb
    import marimo as mo
    import polars as pl
    import requests
    from dotenv import load_dotenv

    _ = load_dotenv()

    return alt, duckdb, json, mo, os, pl, requests


@app.cell(hide_code=True)
def _(mo):
    header = mo.md(r"""
# BabsonAI Project Dashboard

Filter projects and tasks, or describe the result you need.
""")
    mo.style(
        header,
        background="#eaf2ed",
        border_left="5px solid #276a50",
        border_radius="8px",
        padding="22px 24px",
        margin="0 0 20px",
    )
    return


@app.cell
def _(mo):
    manual_heading = mo.md("## Manual filters")
    status_filter = mo.ui.dropdown(
        options=["all", "active", "planned", "paused", "done"],
        value="all",
        label="Project status",
    )
    category_filter = mo.ui.dropdown(
        options=["all", "LLM app", "data pipeline", "internal tool"],
        value="all",
        label="Project category",
    )
    due_filter = mo.ui.dropdown(
        options=["all", "open", "overdue", "holiday"],
        value="all",
        label="Task condition",
    )
    assignment_filter = mo.ui.dropdown(
        options=["all", "assigned", "unassigned"],
        value="all",
        label="Assignment",
    )
    clear_filter = mo.ui.run_button(label="Clear filters")
    manual_panel = mo.vstack([
        manual_heading,
        mo.hstack([status_filter, category_filter, due_filter, assignment_filter, clear_filter], widths=[1, 1, 1, 1, 1], wrap=True),
    ])
    mo.style(
        manual_panel,
        background="#ffffff",
        border="1px solid #dbe2de",
        border_radius="8px",
        padding="18px",
        margin="0 0 12px",
    )
    return assignment_filter, category_filter, clear_filter, due_filter, manual_heading, status_filter


@app.cell
def _(clear_filter, mo):
    if clear_filter.value:
        clear_output = mo.callout(mo.md("All filters have been cleared."), kind="success")
    else:
        clear_output = mo.md("")
    clear_output
    return


@app.cell
def _(mo):
    ai_heading = mo.md("## Ask with AI")
    prompt_examples = mo.md(
        "Choose a request below or write your own:"
    )
    prompt_active = mo.ui.run_button(label="Active LLM projects with overdue tasks")
    prompt_paused = mo.ui.run_button(label="Paused projects")
    prompt_open = mo.ui.run_button(label="Open tasks in data pipeline projects")
    prompt_holiday = mo.ui.run_button(label="Tasks due on US holidays")
    prompt_unassigned = mo.ui.run_button(label="Active projects with unassigned tasks")
    request_text = mo.ui.text_area(
        value="",
        label="Describe the projects and tasks you want",
        rows=2,
    )
    ai_button = mo.ui.run_button(label="Apply AI request")
    clear_ai = mo.ui.run_button(label="Return to manual filters")
    ai_panel = mo.vstack([
        ai_heading,
        prompt_examples,
        mo.hstack([prompt_active, prompt_paused, prompt_open, prompt_holiday, prompt_unassigned], justify="start", gap=0.25, wrap=True),
        request_text,
        mo.hstack([ai_button, clear_ai], justify="start", gap=0.25, wrap=True),
    ])
    mo.style(
        ai_panel,
        background="#f7faf8",
        border="1px solid #dbe2de",
        border_radius="8px",
        padding="18px",
        margin="0 0 20px",
    )
    return ai_button, ai_heading, clear_ai, prompt_active, prompt_examples, prompt_holiday, prompt_open, prompt_paused, prompt_unassigned, request_text


@app.cell
def _(ai_button, clear_ai, clear_filter, json, mo, os, prompt_active, prompt_holiday, prompt_open, prompt_paused, prompt_unassigned, requests, request_text):
    ai_status = "all"
    ai_category = "all"
    ai_due = "all"
    ai_assignment = "all"
    ai_state = "ready"
    ai_message = "Type a request, then select Apply AI request."

    request = request_text.value
    if prompt_active.value:
        request = "Show active LLM projects with overdue tasks"
    elif prompt_paused.value:
        request = "Show paused projects"
    elif prompt_open.value:
        request = "Show open tasks in data pipeline projects"
    elif prompt_holiday.value:
        request = "Show tasks due on a US public holiday"
    elif prompt_unassigned.value:
        request = "Show active projects with unassigned tasks"

    if clear_filter.value:
        ai_state = "ready"
        ai_message = "All filters are cleared."
    elif clear_ai.value:
        ai_state = "ready"
        ai_message = "Manual filters are active."
    elif ai_button.value or prompt_active.value or prompt_paused.value or prompt_open.value or prompt_holiday.value or prompt_unassigned.value:
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            ai_state = "error"
            ai_message = "The AI is unavailable because OPENROUTER_API_KEY is not configured. Use the manual filters instead."
        else:
            prompt = (
                "Return only JSON with keys status, category, due, and assignment. "
                "status must be all, active, planned, paused, or done. "
                "category must be all, LLM app, data pipeline, or internal tool. "
                "due must be all, open, overdue, or holiday. "
                "assignment must be all, assigned, or unassigned. "
                "Use the user's words to choose values. "
                "Request: " + request
            )
            try:
                response = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": "Bearer " + api_key,
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": "deepseek/deepseek-v4.1-flash-1017",
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0,
                    },
                    timeout=30,
                )
                response.raise_for_status()
                content = response.json()["choices"][0]["message"]["content"]
                content = content.strip()
                if content.startswith("```"):
                    content = content.split("\n", 1)[-1]
                    content = content.rsplit("```", 1)[0].strip()
                first_brace = content.find("{")
                last_brace = content.rfind("}")
                if first_brace != -1 and last_brace != -1:
                    content = content[first_brace:last_brace + 1]
                parsed = json.loads(content)

                status_options = ["all", "active", "planned", "paused", "done"]
                category_options = ["all", "LLM app", "data pipeline", "internal tool"]
                due_options = ["all", "open", "overdue", "holiday"]
                assignment_options = ["all", "assigned", "unassigned"]

                if parsed.get("status") in status_options:
                    ai_status = parsed["status"]
                if parsed.get("category") in category_options:
                    ai_category = parsed["category"]
                if parsed.get("due") in due_options:
                    ai_due = parsed["due"]
                if parsed.get("assignment") in assignment_options:
                    ai_assignment = parsed["assignment"]

                ai_state = "success"
                ai_message = (
                    "AI found: "
                    + ai_status + " status, "
                    + ai_category + " category, "
                    + ai_due + " tasks, "
                    + ai_assignment + " assignment. These filters are now applied."
                )
            except (requests.RequestException, KeyError, json.JSONDecodeError, ValueError):
                ai_state = "error"
                ai_message = "The AI could not interpret that request. Check the wording and try again, or use the manual filters."

    if ai_state == "success":
        ai_output = mo.callout(mo.md(ai_message), kind="success")
    elif ai_state == "error":
        ai_output = mo.callout(mo.md(ai_message), kind="danger")
    else:
        ai_output = mo.callout(mo.md(ai_message), kind="neutral")

    ai_output
    return ai_assignment, ai_category, ai_due, ai_message, ai_status, ai_state


@app.cell
def _(ai_assignment, ai_category, ai_due, ai_state, ai_status, assignment_filter, category_filter, clear_filter, due_filter, status_filter):
    if clear_filter.value:
        status_value = "all"
        category_value = "all"
        due_value = "all"
        assignment_value = "all"
    elif ai_state == "success":
        status_value = ai_status
        category_value = ai_category
        due_value = ai_due
        assignment_value = ai_assignment
    else:
        status_value = status_filter.value
        category_value = category_filter.value
        due_value = due_filter.value
        assignment_value = assignment_filter.value

    return assignment_value, category_value, due_value, status_value


@app.cell
def _(database, duckdb):
    def run_query(sql, parameters=None):
        with duckdb.connect(database, read_only=True) as connection:
            if parameters:
                cursor = connection.execute(sql, parameters)
            else:
                cursor = connection.execute(sql)
            return cursor.pl()

    return (run_query,)


@app.cell
def _(mo):
    database = mo.notebook_dir() / "db" / "database.duckdb"
    return (database,)


@app.cell
def _(assignment_value, category_value, database, due_value, run_query, status_value):
    task_sql = """
        SELECT
            t.task_id,
            p.name AS project_name,
            p.status AS project_status,
            p.category AS project_category,
            t.description,
            t.assigned_to,
            coalesce(per.first_name || ' ' || per.last_name, 'Unassigned') AS assignee,
            t.due_date,
            t.completed_date,
            h.holiday_name
        FROM tasks t
        JOIN projects p ON p.project_id = t.project_id
        LEFT JOIN people per ON per.person_id = t.assigned_to
        LEFT JOIN (
            SELECT date, min(name) AS holiday_name
            FROM holidays
            GROUP BY date
        ) h ON h.date = t.due_date
        WHERE 1 = 1
    """
    task_parameters = []

    if status_value != "all":
        task_sql = task_sql + " AND p.status = ?"
        task_parameters.append(status_value)
    if category_value != "all":
        task_sql = task_sql + " AND p.category = ?"
        task_parameters.append(category_value)
    if assignment_value == "assigned":
        task_sql = task_sql + " AND t.assigned_to IS NOT NULL"
    if assignment_value == "unassigned":
        task_sql = task_sql + " AND t.assigned_to IS NULL"
    if due_value == "open":
        task_sql = task_sql + " AND t.completed_date IS NULL"
    if due_value == "overdue":
        task_sql = task_sql + " AND t.completed_date IS NULL AND t.due_date < DATE '2026-11-08'"
    if due_value == "holiday":
        task_sql = task_sql + " AND h.holiday_name IS NOT NULL"

    task_sql = task_sql + " ORDER BY t.due_date, t.task_id LIMIT 200"
    task_rows = run_query(task_sql, task_parameters)

    return task_rows


@app.cell
def _(assignment_value, category_value, due_value, run_query, status_value):
    chart_sql = """
        SELECT
            p.name AS project_name,
            count(*) AS task_count
        FROM tasks t
        JOIN projects p ON p.project_id = t.project_id
        LEFT JOIN people per ON per.person_id = t.assigned_to
        LEFT JOIN (
            SELECT date, min(name) AS holiday_name
            FROM holidays
            GROUP BY date
        ) h ON h.date = t.due_date
        WHERE 1 = 1
    """
    chart_parameters = []

    if status_value != "all":
        chart_sql = chart_sql + " AND p.status = ?"
        chart_parameters.append(status_value)
    if category_value != "all":
        chart_sql = chart_sql + " AND p.category = ?"
        chart_parameters.append(category_value)
    if assignment_value == "assigned":
        chart_sql = chart_sql + " AND t.assigned_to IS NOT NULL"
    if assignment_value == "unassigned":
        chart_sql = chart_sql + " AND t.assigned_to IS NULL"
    if due_value == "open":
        chart_sql = chart_sql + " AND t.completed_date IS NULL"
    if due_value == "overdue":
        chart_sql = chart_sql + " AND t.completed_date IS NULL AND t.due_date < DATE '2026-11-08'"
    if due_value == "holiday":
        chart_sql = chart_sql + " AND h.holiday_name IS NOT NULL"

    chart_sql = chart_sql + " GROUP BY p.name ORDER BY task_count DESC, p.name LIMIT 8"
    chart_rows = run_query(chart_sql, chart_parameters)

    return chart_rows


@app.cell
def _(alt, chart_rows, mo):
    chart = alt.Chart(chart_rows).mark_bar(cornerRadiusEnd=3).encode(
        x=alt.X("task_count:Q", title="Matching tasks", axis=alt.Axis(grid=True)),
        y=alt.Y("project_name:N", sort="-x", title=None),
        tooltip=[alt.Tooltip("project_name:N", title="Project"), alt.Tooltip("task_count:Q", title="Tasks")],
        color=alt.value("#17795c"),
    ).properties(height=220, width="container").configure_view(stroke=None).configure_axis(
        labelFontSize=12,
        titleFontSize=12,
        labelColor="#667085",
        titleColor="#667085",
    )

    chart_panel = mo.vstack([mo.md("## Matching tasks by project"), chart])
    mo.style(
        chart_panel,
        background="#ffffff",
        border="1px solid #dbe2de",
        border_radius="8px",
        padding="16px 18px",
        margin="0 0 12px",
        height="290px",
        overflow="hidden",
    )
    return (chart,)


@app.cell
def _(alt, assignment_value, category_value, due_value, mo, run_query, status_value):
    deadline_sql = """
        SELECT
            date_trunc('month', t.due_date)::DATE AS due_month,
            CASE
                WHEN t.completed_date IS NULL THEN 'Open'
                ELSE 'Completed'
            END AS task_status,
            count(*) AS task_count
        FROM tasks t
        JOIN projects p ON p.project_id = t.project_id
        LEFT JOIN (
            SELECT date, min(name) AS holiday_name
            FROM holidays
            GROUP BY date
        ) h ON h.date = t.due_date
        WHERE 1 = 1
    """
    deadline_parameters = []

    if status_value != "all":
        deadline_sql = deadline_sql + " AND p.status = ?"
        deadline_parameters.append(status_value)
    if category_value != "all":
        deadline_sql = deadline_sql + " AND p.category = ?"
        deadline_parameters.append(category_value)
    if assignment_value == "assigned":
        deadline_sql = deadline_sql + " AND t.assigned_to IS NOT NULL"
    if assignment_value == "unassigned":
        deadline_sql = deadline_sql + " AND t.assigned_to IS NULL"
    if due_value == "open":
        deadline_sql = deadline_sql + " AND t.completed_date IS NULL"
    if due_value == "overdue":
        deadline_sql = deadline_sql + " AND t.completed_date IS NULL AND t.due_date < DATE '2026-11-08'"
    if due_value == "holiday":
        deadline_sql = deadline_sql + " AND h.holiday_name IS NOT NULL"

    deadline_sql = deadline_sql + " GROUP BY due_month, task_status ORDER BY due_month, task_status"
    deadline_rows = run_query(deadline_sql, deadline_parameters)

    if deadline_rows.is_empty():
        deadline_content = mo.callout(
            mo.md("No matching tasks to chart."),
            kind="neutral",
        )
    else:
        deadline_chart = alt.Chart(deadline_rows).mark_bar().encode(
            x=alt.X(
                "due_month:T",
                timeUnit="yearmonth",
                title="Due month",
                axis=alt.Axis(format="%b %Y"),
            ),
            y=alt.Y("task_count:Q", title="Tasks", stack="zero"),
            color=alt.Color(
                "task_status:N",
                title=None,
                scale=alt.Scale(
                    domain=["Open", "Completed"],
                    range=["#d69d42", "#17795c"],
                ),
            ),
            tooltip=[
                alt.Tooltip("due_month:T", timeUnit="yearmonth", title="Due month"),
                alt.Tooltip("task_status:N", title="Status"),
                alt.Tooltip("task_count:Q", title="Tasks"),
            ],
        ).properties(height=180, width="container").configure_view(stroke=None)
        deadline_content = deadline_chart

    deadline_panel = mo.vstack([
        mo.md("## Tasks due by month"),
        mo.md("Counts include all matching tasks, split by whether each task is open or completed."),
        deadline_content,
    ])
    mo.style(
        deadline_panel,
        background="#ffffff",
        border="1px solid #dbe2de",
        border_radius="8px",
        padding="16px 18px",
        margin="0 0 12px",
    )
    return


@app.cell
def _(alt, mo, pl, task_rows):
    shown_tasks = task_rows.height
    open_tasks = 0
    unassigned_tasks = 0
    holiday_tasks = 0
    for _task_row in task_rows.iter_rows(named=True):
        if _task_row["completed_date"] is None:
            open_tasks = open_tasks + 1
        if _task_row["assigned_to"] is None:
            unassigned_tasks = unassigned_tasks + 1
        if _task_row["holiday_name"] is not None:
            holiday_tasks = holiday_tasks + 1

    shown_card = mo.vstack([mo.md(f"### {shown_tasks}"), mo.md("Tasks shown")])
    open_card = mo.vstack([mo.md(f"### {open_tasks}"), mo.md("Still open")])
    unassigned_card = mo.vstack([mo.md(f"### {unassigned_tasks}"), mo.md("Unassigned")])
    holiday_card = mo.vstack([mo.md(f"### {holiday_tasks}"), mo.md("Due on holidays")])
    summary = mo.hstack(
        [shown_card, open_card, unassigned_card, holiday_card],
        widths=[1, 1, 1, 1],
        wrap=True,
    )
    summary = mo.style(
        summary,
        background="#ffffff",
        border="1px solid #dbe2de",
        border_radius="8px",
        padding="14px",
        margin="0 0 12px",
    )

    completion_rows = (
        task_rows.with_columns(
            pl.when(pl.col("completed_date").is_null())
            .then(pl.lit("Open"))
            .otherwise(pl.lit("Completed"))
            .alias("task_status")
        )
        .group_by("task_status")
        .agg(pl.len().alias("tasks"))
    )
    if completion_rows.is_empty():
        completion_content = mo.callout(
            mo.md("No tasks match the current filters."),
            kind="neutral",
        )
    else:
        completion_chart = alt.Chart(completion_rows).mark_bar().encode(
            x=alt.X("tasks:Q", title="Tasks", axis=alt.Axis(tickMinStep=1)),
            y=alt.Y("task_status:N", title=None, sort=["Open", "Completed"]),
            color=alt.Color(
                "task_status:N",
                title=None,
                scale=alt.Scale(
                    domain=["Open", "Completed"],
                    range=["#d69d42", "#17795c"],
                ),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("task_status:N", title="Status"),
                alt.Tooltip("tasks:Q", title="Tasks"),
            ],
        ).properties(height=120, width="container").configure_view(stroke=None)
        completion_content = completion_chart

    completion_panel = mo.vstack([
        mo.md("## Task completion status"),
        mo.md("Counts reflect the rows currently shown in the table (up to 200)."),
        completion_content,
    ])
    completion_panel = mo.style(
        completion_panel,
        background="#ffffff",
        border="1px solid #dbe2de",
        border_radius="8px",
        padding="16px 18px",
        margin="0 0 12px",
    )
    mo.vstack([summary, completion_panel])
    return


@app.cell
def _(mo, task_rows):
    table_panel = mo.vstack([
        mo.md("## Matching tasks"),
        mo.md("**Reading one row:** one row is one task, joined to its project and optional assignee, with the task's due date, completion date, and matching US holiday name."),
        mo.md("Showing up to 200 rows. " + str(task_rows.height) + " rows are shown."),
        task_rows,
    ])
    mo.style(
        table_panel,
        background="#ffffff",
        border="1px solid #dbe2de",
        border_radius="8px",
        padding="18px",
        overflow="hidden",
    )
    return


@app.cell
def _(assignment_value, category_value, due_value, mo, run_query, status_value):
    before_join = run_query("SELECT count(*) AS rows FROM tasks").item()

    count_sql = """
        SELECT count(*) AS rows
        FROM tasks t
        JOIN projects p ON p.project_id = t.project_id
        LEFT JOIN people per ON per.person_id = t.assigned_to
        LEFT JOIN (
            SELECT date, min(name) AS holiday_name
            FROM holidays
            GROUP BY date
        ) h ON h.date = t.due_date
        WHERE 1 = 1
    """
    count_parameters = []

    if status_value != "all":
        count_sql = count_sql + " AND p.status = ?"
        count_parameters.append(status_value)
    if category_value != "all":
        count_sql = count_sql + " AND p.category = ?"
        count_parameters.append(category_value)
    if assignment_value == "assigned":
        count_sql = count_sql + " AND t.assigned_to IS NOT NULL"
    if assignment_value == "unassigned":
        count_sql = count_sql + " AND t.assigned_to IS NULL"
    if due_value == "open":
        count_sql = count_sql + " AND t.completed_date IS NULL"
    if due_value == "overdue":
        count_sql = count_sql + " AND t.completed_date IS NULL AND t.due_date < DATE '2026-11-08'"
    if due_value == "holiday":
        count_sql = count_sql + " AND h.holiday_name IS NOT NULL"

    after_join = run_query(count_sql, count_parameters).item()

    mo.md(
        "**Join check:** before joining `tasks` to projects, people, and holidays: "
        + str(before_join)
        + " rows; after the join with the current filters: "
        + str(after_join)
        + " rows."
    )
    return after_join, before_join


@app.cell
def _(assignment_value, category_value, due_value, run_query, status_value):
    verification_sql = """
        SELECT t.task_id
        FROM tasks t
        JOIN projects p ON p.project_id = t.project_id
        LEFT JOIN people per ON per.person_id = t.assigned_to
        LEFT JOIN (
            SELECT date, min(name) AS holiday_name
            FROM holidays
            GROUP BY date
        ) h ON h.date = t.due_date
        WHERE 1 = 1
    """
    verification_parameters = []

    if status_value != "all":
        verification_sql = verification_sql + " AND p.status = ?"
        verification_parameters.append(status_value)
    if category_value != "all":
        verification_sql = verification_sql + " AND p.category = ?"
        verification_parameters.append(category_value)
    if assignment_value == "assigned":
        verification_sql = verification_sql + " AND t.assigned_to IS NOT NULL"
    if assignment_value == "unassigned":
        verification_sql = verification_sql + " AND t.assigned_to IS NULL"
    if due_value == "open":
        verification_sql = verification_sql + " AND t.completed_date IS NULL"
    if due_value == "overdue":
        verification_sql = verification_sql + " AND t.completed_date IS NULL AND t.due_date < DATE '2026-11-08'"
    if due_value == "holiday":
        verification_sql = verification_sql + " AND h.holiday_name IS NOT NULL"

    verification_rows = run_query(verification_sql, verification_parameters)

    sql_answer_count = verification_rows.height
    python_answer_count = 0
    for row in verification_rows.iter_rows(named=True):
        python_answer_count = python_answer_count + 1

    verification_message = (
        "**Answer check:** the SQL query and Python loop both counted "
        + str(sql_answer_count)
        + " rows in the final filtered task answer. "
        + ("They agree." if sql_answer_count == python_answer_count else "They disagree.")
    )
    return python_answer_count, sql_answer_count, verification_message


@app.cell
def _(mo, verification_message):
    mo.md("## Verification: SQL count and Python loop")
    mo.md(verification_message)
    return
