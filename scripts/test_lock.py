#!/usr/bin/env python3
"""Record the test files before coding starts, then detect any change to them.

  test_lock.py lock   <docs/se/slug>                    writes test-lock.json, prints a digest
  test_lock.py verify <docs/se/slug> --digest <digest>  exit 0 unchanged, exit 1 changed
"""
import argparse
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import find_test_files, project_root  # noqa: E402


def snapshot(root):
    hashes = {}
    for rel in find_test_files(root):
        with open(os.path.join(root, rel), "rb") as handle:
            hashes[rel] = hashlib.sha256(handle.read()).hexdigest()
    return hashes


def digest_of(hashes):
    return hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()[:16]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["lock", "verify"])
    parser.add_argument("work_dir")
    parser.add_argument("--digest", help="digest printed by lock; proves the lock file was not edited")
    args = parser.parse_args()
    lock_path = os.path.join(args.work_dir, "test-lock.json")
    current = snapshot(project_root(os.getcwd()))

    if args.action == "lock":
        if not current:
            sys.exit("No test files found, so there is nothing to lock.")
        with open(lock_path, "w") as handle:
            json.dump(current, handle, indent=2, sort_keys=True)
        print(f"Locked {len(current)} test files. Digest: {digest_of(current)}")
        return

    if not args.digest:
        parser.error("verify needs --digest")
    with open(lock_path) as handle:
        locked = json.load(handle)
    if digest_of(locked) != args.digest:
        sys.exit("FAIL: test-lock.json itself was changed after locking.")
    problems = [f"deleted:  {p}" for p in sorted(locked.keys() - current.keys())]
    problems += [f"added:    {p}" for p in sorted(current.keys() - locked.keys())]
    problems += [f"modified: {p}" for p in sorted(locked.keys() & current.keys()) if locked[p] != current[p]]
    if problems:
        sys.exit("FAIL: tests changed after locking\n" + "\n".join(problems))
    print(f"OK: {len(locked)} test files unchanged.")


if __name__ == "__main__":
    main()
