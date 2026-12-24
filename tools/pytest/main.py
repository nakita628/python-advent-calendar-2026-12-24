"""pytest を Bazel のテストとして動かす（defs.bzl）。引数はテストファイル。

Bazel は、リポジトリと同じ並びのディレクトリ（runfiles）の先頭でテストを始める。
"""

import os
import sys

import pytest


def main() -> int:
    # runfiles には書き込めないので、キャッシュは使わない。
    arguments = ["--config-file=pyproject.toml", "--rootdir=.", "-p", "no:cacheprovider"]
    # 一時ファイルと結果は、Bazel が指定する場所に置く。
    if directory := os.environ.get("TEST_TMPDIR"):
        arguments.append(f"--basetemp={directory}/pytest")
    if report := os.environ.get("XML_OUTPUT_FILE"):
        arguments.append(f"--junitxml={report}")
    # `bazel test --test_filter=<式>` は `pytest -k <式>` と同じ。
    if only := os.environ.get("TESTBRIDGE_TEST_ONLY"):
        arguments += ["-k", only]
    return pytest.main([*arguments, *sys.argv[1:]])


if __name__ == "__main__":
    sys.exit(main())
