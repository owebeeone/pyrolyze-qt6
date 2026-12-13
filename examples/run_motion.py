import pyrolyze  # Install the import hook before importing the UI.
from pyrolyze_qt6.native_host import mount_root

from motion_ui import motion_demo


if __name__ == "__main__":
    root = mount_root(motion_demo)
    try:
        raise SystemExit(root.host.exec())
    finally:
        root.close()
