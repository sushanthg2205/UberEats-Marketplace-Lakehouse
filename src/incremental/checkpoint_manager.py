
import json
from datetime import UTC, datetime
from pathlib import Path


class CheckpointManager:
    """Manages pipeline checkpoints using a JSON file."""

    def __init__(self, checkpoint_dir="data/checkpoints"):
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        self.checkpoint_file = (
            self.checkpoint_dir / "pipeline_checkpoints.json"
        )

        self.checkpoints = self._load()

    def _load(self):
        if not self.checkpoint_file.exists():
            return {}

        with open(
            self.checkpoint_file,
            encoding="utf-8"
        ) as file:
            return json.load(file)

    def _save(self):
        with open(
            self.checkpoint_file,
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                self.checkpoints,
                file,
                indent=4
            )

    def get_checkpoint(self, pipeline_name):
        return self.checkpoints.get(pipeline_name)

    def update_checkpoint(
        self,
        pipeline_name,
        last_processed_value,
        records_processed
    ):
        self.checkpoints[pipeline_name] = {
            "last_processed_value": str(last_processed_value),
            "records_processed": records_processed,
            "updated_at": datetime.now(UTC).isoformat()
        }

        self._save()

    def reset_checkpoint(self, pipeline_name):
        if pipeline_name in self.checkpoints:
            del self.checkpoints[pipeline_name]
            self._save()

    def get_all_checkpoints(self):
        return self.checkpoints
