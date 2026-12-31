"""Testes unitários da camada de domínio e serviços (sem banco ou Flask)."""

import pytest

from app.domain.entities import Task, TaskStatus
from app.domain.exceptions import ValidationError
from app.services.project_service import ProjectService


def test_task_status_from_str_accepts_valid_values():
    assert TaskStatus.from_str("todo") == TaskStatus.TODO
    assert TaskStatus.from_str(" DOING ") == TaskStatus.DOING
    assert TaskStatus.from_str("Done") == TaskStatus.DONE


def test_task_status_from_str_rejects_invalid_value():
    with pytest.raises(ValueError):
        TaskStatus.from_str("archived")


def test_calculate_progress_states():
    assert ProjectService.calculate_progress([]).state == "empty"

    pending_tasks = [Task(id=1, project_id=1, title="A", description="", status=TaskStatus.TODO)]
    pending_prog = ProjectService.calculate_progress(pending_tasks)
    assert pending_prog.state == "pending"
    assert pending_prog.percent_done == 0

    in_progress_tasks = [
        Task(id=1, project_id=1, title="A", description="", status=TaskStatus.TODO),
        Task(id=2, project_id=1, title="B", description="", status=TaskStatus.DOING),
    ]
    in_prog = ProjectService.calculate_progress(in_progress_tasks)
    assert in_prog.state == "in_progress"
    assert in_prog.percent_done == 0

    done_tasks = [
        Task(id=1, project_id=1, title="A", description="", status=TaskStatus.DONE),
        Task(id=2, project_id=1, title="B", description="", status=TaskStatus.DONE),
    ]
    done_prog = ProjectService.calculate_progress(done_tasks)
    assert done_prog.state == "completed"
    assert done_prog.percent_done == 100
