# SPDX-FileCopyrightText: 2026 Veit Schiele
#
# SPDX-License-Identifier: BSD-3-Clause

"""Benchmarks for the command line interface."""

import pytest

from typer.testing import CliRunner

from cusy.tasks import app


runner = CliRunner()


@pytest.fixture
def cli(filled_db, monkeypatch):
    """Return a function that runs the CLI against a filled database."""
    monkeypatch.setenv("ITEMS_DB_DIR", filled_db.path().as_posix())
    # The CLI opens the database itself.
    filled_db.close()

    def run(*args):
        """Invoke the CLI with `args`."""
        return runner.invoke(app, list(args))

    return run


@pytest.mark.parametrize(
    "args",
    [
        pytest.param((), id="all"),
        pytest.param(("--owner", "veit", "--state", "todo"), id="filtered"),
    ],
)
def test_cli_list(benchmark, cli, args):
    """Render the task table with ``cusy.tasks list``."""
    benchmark(cli, "list", *args)


def test_cli_add(benchmark, cli):
    """Add a task with ``cusy.tasks add``."""
    benchmark(cli, "add", "Write", "benchmarks", "--owner", "veit")


def test_cli_count(benchmark, cli):
    """Count the tasks with ``cusy.tasks count``."""
    benchmark(cli, "count")
