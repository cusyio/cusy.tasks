# SPDX-FileCopyrightText: 2026 Veit Schiele
#
# SPDX-License-Identifier: BSD-3-Clause

"""Benchmarks for the Python API."""

import pytest

from cusy.tasks import Task, TasksDB


def test_open_db(benchmark, filled_db):
    """Open an existing database, count its tasks and close it.

    Every CLI command pays this cost once.
    """
    path = filled_db.path()

    def open_count_close():
        """Open the database, count its tasks and close it."""
        db = TasksDB(path)
        db.count()
        db.close()

    benchmark(open_count_close)


def test_add_task(benchmark, filled_db):
    """Add a single task to a database that already contains tasks."""
    benchmark(filled_db.add_task, Task(summary="New task", owner="veit"))


def test_add_many_tasks(benchmark, empty_db, make_tasks):
    """Add 100 tasks one by one to an empty database."""
    tasks = make_tasks(100)

    def add_all():
        """Add all tasks to the database."""
        for task in tasks:
            empty_db.add_task(task)

    benchmark.pedantic(add_all, setup=empty_db.delete_all, rounds=3)


def test_get_task(benchmark, filled_db, middle_id):
    """Retrieve one task by its ID."""
    benchmark(filled_db.get_task, middle_id)


@pytest.mark.parametrize(
    ("owner", "state"),
    [
        pytest.param(None, None, id="all"),
        pytest.param("veit", None, id="owner"),
        pytest.param(None, "done", id="state"),
        pytest.param("vsc", "in progress", id="owner_and_state"),
    ],
)
def test_list_tasks(benchmark, filled_db, owner, state):
    """List tasks, optionally filtered by owner and/or state."""
    benchmark(filled_db.list_tasks, owner=owner, state=state)


def test_count(benchmark, filled_db):
    """Count the tasks in the database."""
    benchmark(filled_db.count)


def test_update_task(benchmark, filled_db, middle_id):
    """Update the owner and summary of one task."""
    benchmark(
        filled_db.update_task,
        middle_id,
        Task(summary="Updated summary", owner="vsc", state=None),
    )


def test_finish(benchmark, filled_db, middle_id):
    """Set the state of one task to 'done'."""
    benchmark(filled_db.finish, middle_id)


def test_delete_task(benchmark, filled_db):
    """Delete one task from the database."""

    def setup():
        """Add the task that the benchmark deletes."""
        task_id = filled_db.add_task(Task(summary="To delete"))
        return (task_id,), {}

    benchmark.pedantic(filled_db.delete_task, setup=setup, rounds=3)
