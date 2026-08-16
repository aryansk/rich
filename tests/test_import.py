import subprocess
import sys


def _import_in_subprocess(exception_code):
    """Import rich in a subprocess while os.getcwd() raises an error."""
    script = (
        "import os\n"
        "from unittest.mock import patch\n"
        "with patch.object(os, 'getcwd', side_effect=("
        f"{exception_code}"
        ")):\n"
        "    import rich\n"
        "    print(repr(rich._IMPORT_CWD))\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def test_import_cwd_permission_error():
    """Importing rich must not fail when os.getcwd() raises PermissionError.

    Regression test for https://github.com/Textualize/rich/issues/4201.
    """
    output = _import_in_subprocess("PermissionError(1, 'Operation not permitted')")
    assert output == "''"


def test_import_cwd_file_not_found():
    """A deleted cwd (FileNotFoundError) still falls back gracefully."""
    output = _import_in_subprocess("FileNotFoundError(2, 'No such file or directory')")
    assert output == "''"
