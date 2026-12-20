import pandas as pd
import pytest

from src.incremental.cdc_processor import CDCProcessor


@pytest.fixture
def processor():
    return CDCProcessor()


def test_detect_insert(processor):
    source = pd.DataFrame({
        "customer_id": [1, 2, 3, 4],
        "city": ["Hyderabad", "Mumbai", "Delhi", "Pune"]
    })

    target = pd.DataFrame({
        "customer_id": [1, 2, 3],
        "city": ["Hyderabad", "Mumbai", "Delhi"]
    })

    changes = processor.detect_changes(
        source, target, "customer_id"
    )

    assert len(changes["inserts"]) == 1
    assert changes["inserts"].iloc[0]["customer_id"] == 4
    assert len(changes["updates"]) == 0
    assert len(changes["deletes"]) == 0


def test_detect_update(processor):
    source = pd.DataFrame({
        "customer_id": [1, 2],
        "city": ["Hyderabad", "Bengaluru"]
    })

    target = pd.DataFrame({
        "customer_id": [1, 2],
        "city": ["Hyderabad", "Mumbai"]
    })

    changes = processor.detect_changes(
        source, target, "customer_id"
    )

    assert len(changes["updates"]) == 1
    assert changes["updates"].iloc[0]["customer_id"] == 2
    assert changes["updates"].iloc[0]["city"] == "Bengaluru"


def test_detect_delete(processor):
    source = pd.DataFrame({
        "customer_id": [1, 2],
        "city": ["Hyderabad", "Mumbai"]
    })

    target = pd.DataFrame({
        "customer_id": [1, 2, 3],
        "city": ["Hyderabad", "Mumbai", "Chennai"]
    })

    changes = processor.detect_changes(
        source, target, "customer_id"
    )

    assert len(changes["deletes"]) == 1
    assert changes["deletes"].iloc[0]["customer_id"] == 3


def test_apply_insert_update_delete(processor):
    source = pd.DataFrame({
        "customer_id": [1, 2, 4],
        "city": ["Hyderabad", "Bengaluru", "Pune"]
    })

    target = pd.DataFrame({
        "customer_id": [1, 2, 3],
        "city": ["Hyderabad", "Mumbai", "Chennai"]
    })

    result = processor.apply_changes(
        source, target, "customer_id"
    )

    result = result.sort_values(
        "customer_id"
    ).reset_index(drop=True)

    assert len(result) == 3
    assert result["customer_id"].tolist() == [1, 2, 4]
    assert result.loc[1, "city"] == "Bengaluru"
    assert result.loc[2, "city"] == "Pune"


def test_reject_duplicate_source_primary_keys(processor):
    source = pd.DataFrame({
        "customer_id": [1, 1],
        "city": ["Hyderabad", "Mumbai"]
    })

    target = pd.DataFrame({
        "customer_id": [1],
        "city": ["Hyderabad"]
    })

    with pytest.raises(ValueError, match="Duplicate primary keys"):
        processor.detect_changes(
            source, target, "customer_id"
        )


def test_reject_duplicate_target_primary_keys(processor):
    source = pd.DataFrame({
        "customer_id": [1],
        "city": ["Hyderabad"]
    })

    target = pd.DataFrame({
        "customer_id": [1, 1],
        "city": ["Hyderabad", "Mumbai"]
    })

    with pytest.raises(ValueError, match="Duplicate primary keys"):
        processor.detect_changes(
            source, target, "customer_id"
        )


def test_reject_missing_primary_key(processor):
    source = pd.DataFrame({
        "id": [1],
        "city": ["Hyderabad"]
    })

    target = pd.DataFrame({
        "customer_id": [1],
        "city": ["Hyderabad"]
    })

    with pytest.raises(ValueError, match="Primary key"):
        processor.detect_changes(
            source, target, "customer_id"
        )