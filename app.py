import marimo

__generated_with = "0.25.1"
app = marimo.App(width="medium")


@app.cell
def _():
    return


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Name: BabsonAI Project Dashboard

    Question: Show active LLM projects with overdue tasks.
    """)
    return


if __name__ == "__main__":
    app.run()
