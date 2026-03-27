# vim: tabstop=4 shiftwidth=4 softtabstop=4 expandtab:

"""! Main entry point for SaveScummer.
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
import sys
from typing import Any

from savescummer import SaveScummer
from util import Util


class Main:  # pylint: disable=too-few-public-methods
    """! Frame that runs the main application.
    """

    @staticmethod
    def _print_version() -> None:
        """! Print version information.
        """

        info: dict[str, Any] = Util.get_project_info()

        # Print program version information
        print(f"{info['name']} {info['version']}")
        print()
        print(f"Copyright (c) {info['years']} {', '.join(info['authors'])}")
        print()
        print("This is free software; see the source for copying conditions.  There is NO")
        print("warranty; not even for MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.")

    @staticmethod
    def _parse_args() -> argparse.Namespace:
        """! Parse command line arguments.

        @return An object containing the parsed command line arguments.
        """
        info: dict[str, Any] = Util.get_project_info()
        nameversion: str = f"{info['name']} {info['version']}"
        description: str = f"{nameversion} -- {info['summary']}"

        parser: argparse.ArgumentParser = argparse.ArgumentParser(description=description, add_help=False)

        # Note: we're setting required to False even on required arguments and do the checks
        # ourselves below. We're doing that because we want more dynamic --version behaviour

        parser.add_argument('-h', '--help', action="help", help='Show this help message and exit')
        parser.add_argument("-v", "--version", required=False, action="store_true",
                            help="Print the version and exit")

        parser.add_argument("-i", "--copy-initial", required=False, action="store_true",
                            help="Copy the initial version of the file as well")
        parser.add_argument("-d", "--directory", type=str, default=".",
                            help="Target directory to copy files to")

        parser.add_argument("watchlist", nargs='*', metavar="<file to watch>",
                            help="A file to watch")

        args: argparse.Namespace = parser.parse_args()

        if args.version:
            Main._print_version()
            parser.exit()

        if args.watchlist is None or len(args.watchlist) < 1:
            parser.print_help()
            parser.exit()

        return args

    def run(self) -> int:
        """! Run the main SaveScummer application.
        """
        args: argparse.Namespace = Main._parse_args()

        savescummer: SaveScummer = SaveScummer(args)
        return savescummer.run()


def main() -> int:
    """! SaveScummer main function, running the main app.
    """
    main_app: Main = Main()
    return main_app.run()


if __name__ == '__main__':
    sys.exit(main())
