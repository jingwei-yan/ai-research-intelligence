from pathlib import Path

from airi.delivery import EmailDelivery, preview_without_credentials
from airi.storage import StoragePaths


def maybe_email_report(path: Path, *, no_email: bool, dry_run: bool) -> None:
    if no_email:
        print("Email disabled by --no-email.")
        return
    body = path.read_text(encoding="utf-8")
    subject = default_email_subject(path)
    if dry_run:
        preview = preview_without_credentials(
            subject,
            body,
            StoragePaths.default().reports_dir / "email_preview",
        )
        print(f"Dry run email preview: {preview}")
        return
    EmailDelivery.from_env().send(subject, body)
    print("Email sent.")


def default_email_subject(path: Path) -> str:
    report_type = path.parent.name
    date = path.stem
    if report_type == "weekly":
        return f"[AI 技术情报] 周报 - {date}"
    if report_type == "ecosystem":
        return f"[AI 生态雷达] 更新 - {date}"
    if report_type == "alerts":
        return f"[AI 技术情报提醒] {date}"
    if report_type == "eval":
        return f"[AI Research Intelligence] Eval - {date}"
    return f"[AI Research Intelligence] Report - {date}"
