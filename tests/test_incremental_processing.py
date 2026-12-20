import json

import pandas as pd

from src.incremental.checkpoint_manager import CheckpointManager
from src.incremental.incremental_processor import IncrementalProcessor


def test_checkpoint_manager_save_and_load(tmp_path):
    manager = CheckpointManager(
        checkpoint_dir=str(tmp_path)
    )

    manager.update_checkpoint(
        pipeline_name="orders",
        last_processed_value="10000",
        records_processed=10000
    )

    checkpoint = manager.get_checkpoint("orders")

    assert checkpoint["last_processed_value"] == "10000"
    assert checkpoint["records_processed"] == 10000

    checkpoint_file = tmp_path / "pipeline_checkpoints.json"

    assert checkpoint_file.exists()

    with open(checkpoint_file, encoding="utf-8") as file:
        saved_data = json.load(file)

    assert saved_data["orders"]["last_processed_value"] == "10000"


def test_incremental_processor_returns_new_records(tmp_path):
    manager = CheckpointManager(
        checkpoint_dir=str(tmp_path)
    )

    manager.update_checkpoint(
        pipeline_name="orders",
        last_processed_value="10000",
        records_processed=10000
    )

    processor = IncrementalProcessor(
        checkpoint_manager=manager
    )

    source_data = pd.DataFrame({
        "order_id": [10001, 10002, 10003, 10004, 10005],
        "amount": [250, 350, 450, 550, 650]
    })

    result = processor.process_incremental(
        dataframe=source_data,
        pipeline_name="orders",
        tracking_column="order_id"
    )

    assert len(result) == 5
    assert result["order_id"].min() == 10001
    assert result["order_id"].max() == 10005


def test_incremental_processor_returns_all_records_without_checkpoint(
    tmp_path
):
    manager = CheckpointManager(
        checkpoint_dir=str(tmp_path)
    )

    processor = IncrementalProcessor(
        checkpoint_manager=manager
    )

    source_data = pd.DataFrame({
        "order_id": [1, 2, 3],
        "amount": [100, 200, 300]
    })

    result = processor.process_incremental(
        dataframe=source_data,
        pipeline_name="orders",
        tracking_column="order_id"
    )

    assert len(result) == 3


def test_incremental_processor_rejects_missing_tracking_column(tmp_path):
    manager = CheckpointManager(
        checkpoint_dir=str(tmp_path)
    )

    processor = IncrementalProcessor(
        checkpoint_manager=manager
    )

    source_data = pd.DataFrame({
        "order_id": [1, 2, 3]
    })

    try:
        processor.process_incremental(
            dataframe=source_data,
            pipeline_name="orders",
            tracking_column="created_at"
        )
    except ValueError as error:
        assert "created_at" in str(error)
    else:
        raise AssertionError("Expected ValueError for missing tracking column")