from pathlib import Path
import sys


def add_repo_src_to_path():
    here = Path(__file__).resolve()
    repo_root = here.parent.parent
    src = repo_root / "src"

    src_str = str(src)
    if src_str not in sys.path:
        sys.path.insert(0, src_str)

    return repo_root
