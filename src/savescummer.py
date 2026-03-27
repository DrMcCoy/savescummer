# vim: tabstop=4 shiftwidth=4 softtabstop=4 expandtab:

"""! The actual SaveScummer logic.
"""

# SaveScummer - Squirrel away game saves on every change
#
# SaveScummer is the legal property of its developers,
# whose names can be found in the AUTHORS file distributed with this source
# distribution.
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as
# published by the Free Software Foundation, either version 3 of the
# License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

import argparse
import datetime
import shutil
from pathlib import Path

import inotify.adapters


class SaveScummer:  # pylint: disable=too-few-public-methods
    """! SaveScummer logic.
    """

    def __init__(self, args: argparse.Namespace) -> None:
        self._copy_initial = args.copy_initial
        self._target = Path(args.directory).absolute()

        if not self._target.is_dir():
            raise ValueError(f"{self._target} is not a directory")

        self._watchlist = self._evaluate_watchlist(args.watchlist)

    @staticmethod
    def _evaluate_watchlist(files: list[str]) -> dict[Path, list[str]]:
        watchlist: dict[Path, list[str]] = {}

        for file in files:
            filepath = Path(file)

            if not filepath.is_file():
                raise ValueError(f"{filepath} is not a file")

            watchlist.setdefault(filepath.parent.absolute(), []).append(filepath.name)

        return watchlist

    @staticmethod
    def _scum_file(file: Path, target: Path) -> None:
        timestamp = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
        target = Path(str(Path(target / file.name)) + "." + timestamp)

        print(target)
        shutil.copy2(file, target)

    def run(self) -> int:
        """! Run the main logic.
        """

        if self._copy_initial:
            print("Initial copy:")
            for path, filenames in self._watchlist.items():
                for filename in filenames:
                    self._scum_file(path / filename, self._target)

            print("")

        watching = inotify.adapters.Inotify()

        for path in self._watchlist:
            print(f"Watching {str(path)}")
            watching.add_watch(str(path))

        print("")

        for _, type_names, path, filename in watching.event_gen(yield_nones=False):
            if filename is None or filename == "":
                continue

            if filename in self._watchlist.get(Path(path), []):
                if "IN_CLOSE_WRITE" in type_names or "IN_MOVED_TO" in type_names:
                    self._scum_file(Path(path) / filename, self._target)

        return 0
