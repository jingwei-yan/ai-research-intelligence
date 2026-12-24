from __future__ import annotations

from airi.pipeline.reports import render_eval_report
from airi.storage import StateStore, StoragePaths


def main() -> None:
    report = render_eval_report(StateStore(StoragePaths.default()))
    print(f"Eval report: {report}")


if __name__ == "__main__":
    main()
