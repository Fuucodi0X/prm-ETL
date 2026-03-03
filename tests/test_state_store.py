from datetime import UTC, datetime

from prm_etl.core.models import RunRecord
from prm_etl.services.state_store import StateStore


def test_checkpoint_roundtrip(tmp_path):
    store = StateStore(str(tmp_path / "state.sqlite"))
    assert store.get_checkpoint("job1") is None

    store.set_checkpoint("job1", "2026-03-01T00:00:00")
    assert store.get_checkpoint("job1") == "2026-03-01T00:00:00"


def test_run_create_and_update(tmp_path):
    store = StateStore(str(tmp_path / "state.sqlite"))
    run = RunRecord(
        run_id="r1",
        job_id="job1",
        status="running",
        started_at=datetime.now(UTC),
    )
    store.create_run(run)

    run.status = "success"
    run.ended_at = datetime.now(UTC)
    run.row_count = 12
    run.output_file = "/tmp/out.xml"
    store.update_run(run)

    listed = store.list_runs("job1")
    assert len(listed) == 1
    assert listed[0].status == "success"
    assert listed[0].row_count == 12
