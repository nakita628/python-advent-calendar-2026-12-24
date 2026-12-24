"""pytest を Bazel のテストとして動かす。"""

load("@rules_python//python:py_test.bzl", "py_test")

def pytest_test(name, srcs, deps = [], data = [], **kwargs):
    """テストファイルを pytest で実行する。設定は `uv run pytest` と同じ pyproject.toml から読む。

    Args:
      name: ターゲット名
      srcs: テストファイルと、その隣の conftest.py
      deps: テストが import するもの
      data: テストが読むファイル
      **kwargs: py_test に渡す（size や tags）
    """
    py_test(
        name = name,
        srcs = srcs + ["//tools/pytest:main.py"],
        main = "//tools/pytest:main.py",
        # conftest.py は pytest が自分で見つける。
        args = ["$(rootpath %s)" % src for src in srcs if not src.endswith("conftest.py")],
        data = data + ["//:pyproject.toml"],
        deps = deps + [
            "@pypi//anyio",
            "@pypi//pytest",
        ],
        **kwargs
    )
