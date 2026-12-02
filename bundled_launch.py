"""Запуск со встроенным Python из защищённого каталога WindowsApps."""
import os
from pathlib import Path
import shutil
import sys
import tempfile

from main import main


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        scripts = Path(directory) / "tcl"
        shutil.copytree(Path(sys.base_prefix) / "tcl", scripts)
        os.environ["TCL_LIBRARY"] = str(scripts / "tcl8.6")
        os.environ["TK_LIBRARY"] = str(scripts / "tk8.6")
        main()
