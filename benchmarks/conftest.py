# SPDX-FileCopyrightText: 2026 Veit Schiele
#
# SPDX-License-Identifier: BSD-3-Clause

"""Fixtures for the benchmarks."""

import itertools

import pytest

from cusy.tasks import Task, TasksDB


NUM_TASKS = 500
OWNERS = ("veit", "vsc", "")
STATES = ("todo", "in progress", "done")


def _make_tasks(num_tasks):
    """Create a deterministic list of tasks.

    Args:
        num_tasks (int): Number of tasks to create.

    Returns:
        list[Task]: Tasks with rotating owners and states.

    """
    owners = itertools.cycle(OWNERS)
    states = itertools.cycle(STATES)
    return [
        Task(
            summary=f"Task number {i}: review the documentation section",
            owner=next(owners),
            state=next(states),
        )
        for i in range(num_tasks)
    ]


def _fill(db, num_tasks):
    """Add `num_tasks` tasks to a database.

    Args:
        db (TasksDB): The database to fill.
        num_tasks (int): Number of tasks to add.

    """
    for task in _make_tasks(num_tasks):
        db.add_task(task)


@pytest.fixture
def make_tasks():
    """Return the function that creates a deterministic list of tasks."""
    return _make_tasks


@pytest.fixture
def middle_id():
    """ID of a task in the middle of the `filled_db` fixture."""
    return NUM_TASKS // 2


@pytest.fixture
def db_path(tmp_path):
    """Path to an empty temporary database directory."""
    return tmp_path / "tasks_db"


@pytest.fixture
def empty_db(db_path):
    """Return an empty database and close it afterwards."""
    db = TasksDB(db_path)
    yield db
    db.close()


@pytest.fixture
def filled_db(empty_db):
    """Return a database that contains `NUM_TASKS` tasks."""
    _fill(empty_db, NUM_TASKS)
    return empty_db
