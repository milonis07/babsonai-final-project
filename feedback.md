# Product Feedback Evaluation

## Input I Tested

I selected **active** under Project status and **unassigned** under Assignment to find tasks on active projects that do not have an assignee.

## My Prediction

I expected the result to contain only unassigned tasks belonging to active projects, with the assignee column clearly labeling each one **Unassigned**. The matching database query returns 10 tasks.

## What the Product Showed

The dashboard showed 10 task rows, labeled the missing assignees **Unassigned**, and reported that the SQL answer count and Python row-count check agreed. The result matched the expected database count.

## Questions and Feedback From My Friend

My friend looked for tasks associated with active projects and asked whether the dashboard could identify tasks that were overdue or had not been assigned to anyone. They pointed out that missing assignees were not immediately clear.

## “I would want” feedback

- “I need to make the dashboard that I made more detailed, add more visuals and make it more user-friendly.”

## Changes made after the feedback

I changed the task table to display missing assignees as **Unassigned**, added an **Assignment** filter and an AI example for active projects with unassigned tasks. To make the dashboard more detailed and visual, I added task summary cards, a task completion chart, and a chart of tasks due by month. The monthly chart splits tasks into open and completed and uses the full filtered result, not only the first 200 table rows.
