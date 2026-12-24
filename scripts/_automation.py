"""Shared command-line options and delivery for scheduled reports."""

import argparse

from airi.config import ConfigLoadError, load_app_config
from airi.delivery.report import default_email_subject as default_email_subject
from airi.delivery.report import maybe_email_report
from airi.pipeline.jobs import run_report
from airi.pipeline.reports import ReportKind
from airi.storage import StateStore, StoragePaths


def main(kind: ReportKind) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-email", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    if kind != "alerts":
        parser.add_argument("--skip-fetch", action="store_true")
    args = parser.parse_args()

    try:
        report = run_report(
            kind,
            load_app_config(),
            StateStore(StoragePaths.default()),
            skip_fetch=getattr(args, "skip_fetch", False),
            dry_run=args.dry_run,
        )
    except (ConfigLoadError, RuntimeError, OSError) as exc:
        parser.exit(1, f"{kind}: {exc}\n")
    print(f"{kind.title()} report: {report}")
    if kind == "alerts" and "暂无高信号提醒。" in report.read_text(encoding="utf-8"):
        return
    maybe_email_report(report, no_email=args.no_email, dry_run=args.dry_run)
