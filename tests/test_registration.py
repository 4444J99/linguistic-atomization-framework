"""Each entry point's setup_framework() must register the modules on its own.

Registration happens on import, so the check runs in a fresh interpreter: inside
this test session other tests have already imported the packages.
"""

import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    "module", ["cli.main", "cli.simple", "app.components.analysis_engine"]
)
def test_setup_framework_registers_modules_and_adapters(module):
    code = (
        f"from {module} import setup_framework\n"
        "registry = setup_framework()\n"
        "assert 'evaluation' in registry.list_analysis_modules()\n"
        "assert registry.list_adapters()\n"
    )
    subprocess.run(
        [sys.executable, "-c", code],
        cwd=Path(__file__).resolve().parent.parent,
        check=True,
    )
