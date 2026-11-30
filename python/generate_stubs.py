"""Generate the stub package from the native extension in the build tree."""

import ast
import os
import sys
from contextlib import ExitStack
from pathlib import Path

from pybind11_stubgen import main


if __name__ == "__main__":
    module_dir, output_dir = sys.argv[1:]
    sys.path.insert(0, module_dir)

    with ExitStack() as stack:
        # On Windows, Python does not use PATH to resolve extension DLLs.
        dll_dir = Path(sys.prefix) / "Library" / "bin"
        if sys.platform == "win32" and dll_dir.is_dir():
            stack.enter_context(os.add_dll_directory(dll_dir))

        main([
            "--exit-code",
            "--root-suffix=-stubs",
            "--enum-class-locations=buffer_style:geodynamix",
            "--enum-class-locations=resample_algo:geodynamix",
            "--output-dir", output_dir,
            "geodynamix",
        ])

    for stub in (Path(output_dir) / "geodynamix-stubs").rglob("*.pyi"):
        ast.parse(stub.read_bytes(), filename=str(stub))
