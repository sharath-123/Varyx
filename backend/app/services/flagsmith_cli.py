import json
from re import sub
import shutil
import subprocess
from typing import Any

class FlagsmithCLIError(Exception):
    pass

class FlagsmithCLI:
    def __init__(self, project_id: int):
        self.project_id = project_id
        self.executable = shutil.which("flagsmith")

        if not self.executable:
            raise FlagsmithCLIError(
                "FlagSmith CLI is not installed"
            )

    def execute(self, *args:str) -> Any:
        command = [
            self.executable,
            *args,
            "--project",
            str(self.project_id),
            "--json",
            "--no-input",
        ]

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text= True,
                timeout=30,
                check=True,
                shell=False,
            )

        except subprocess.TimeoutExpired as exc :
            raise FlagsmithCLIError(
                "Flagsmith command timed out"
            ) from exc
        except subprocess.CalledProcessError as exc:
            raise FlagsmithCLIError(
                exc.stderr.strip() or "Flagsmith command failed"
            ) from exc

        except OSError as exc:
            raise FlagsmithCLIError(
                "Unable to execute Flagsmith CLI"
            ) from exc

        try:
            return json.loads(result.stdout)

        except json.JSONDecodeError as exc:
            raise FlagsmithCLIError(
                "Invalid JSON response from Flagsmith CLI"
            ) from exc