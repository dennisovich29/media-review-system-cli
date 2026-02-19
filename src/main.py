"""Media Review System entrypoint.

Runs data generation, then prints available commands.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from scripts import generate_fake_data


def main():
    generate_fake_data.main()

    print(r"Move to src\scripts to run the commands ('cd src\scripts') ")
    print("\nAvailable commands:")
    print("  - uv run python create_user.py")
    print("  - uv run python add_review.py")
    print("  - uv run python bulk_review.py")
    print("  - uv run python search.py")
    print("  - uv run python recommend.py")
    print("  - uv run python notifications.py")
    print("  - uv run python generate_fake_data.py")

if __name__ == "__main__":
    main()
