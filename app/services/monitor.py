from datetime import datetime, timezone, timedelta
from botocore.exceptions import BotoCoreError, ClientError
from app.config import settings
from app.aws_client import client

def _demo_data():
    now = datetime.now(timezone.utc)
    return {
        "mode": "demo",
        "region": settings.aws_region,
        "checked_at": now.isoformat(),
        "account": {"account_id": "123456789012", "alias": "demo-account"},
        "ec2": [
            {"instance_id": "i-0demo123456789abc1", "name": "web-prod-01", "state": "running", "instance_type": "t3.medium", "launch_time": (now-timedelta(days=12)).isoformat()},
            {"instance_id": "i-0demo123456789abc2", "name": "worker-prod-01", "state": "running", "instance_type": "t3.small", "launch_time": (now-timedelta(days=4)).isoformat()},
            {"instance_id": "i-0demo123456789abc3", "name": "staging-api", "state": "stopped", "instance_type": "t3.micro", "launch_time": (now-timedelta(days=28)).isoformat()},
        ],
        "s3": [
            {"name": "company-app-assets-demo", "created": (now-timedelta(days=120)).date().isoformat()},
            {"name": "company-backups-demo", "created": (now-timedelta(days=80)).date().isoformat()},
        ],
        "alarms": [
            {"name": "High-CPU-Web", "state": "ALARM", "reason": "Demo: CPU threshold exceeded"},
            {"name": "API-5xx-Rate", "state": "OK", "reason": "Threshold not breached"},
            {"name": "Disk-Usage", "state": "INSUFFICIENT_DATA", "reason": "No recent datapoints"},
        ],
        "summary": {"ec2_total": 3, "ec2_running": 2, "ec2_stopped": 1, "s3_buckets": 2, "alarms_in_alarm": 1, "alarms_ok": 1},
        "warnings": ["Demo data is shown. No AWS account was contacted."],
    }

def collect_live_data():
    result = {
        "mode": "live",
        "region": settings.aws_region,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "account": {"account_id": "Unavailable", "alias": "AWS account"},
        "ec2": [], "s3": [], "alarms": [], "summary": {},
        "warnings": [],
    }
    try:
        sts = client("sts")
        identity = sts.get_caller_identity()
        result["account"] = {"account_id": identity.get("Account", "Unknown"), "alias": identity.get("Arn", "AWS account")}
    except (BotoCoreError, ClientError) as exc:
        result["warnings"].append(f"STS: {exc.__class__.__name__}: {exc}")

    try:
        ec2 = client("ec2")
        paginator = ec2.get_paginator("describe_instances")
        for page in paginator.paginate():
            for reservation in page.get("Reservations", []):
                for instance in reservation.get("Instances", []):
                    tags = {t["Key"]: t["Value"] for t in instance.get("Tags", [])}
                    result["ec2"].append({
                        "instance_id": instance["InstanceId"],
                        "name": tags.get("Name", "(untagged)"),
                        "state": instance.get("State", {}).get("Name", "unknown"),
                        "instance_type": instance.get("InstanceType", "unknown"),
                        "launch_time": instance.get("LaunchTime").isoformat() if instance.get("LaunchTime") else None,
                    })
    except (BotoCoreError, ClientError) as exc:
        result["warnings"].append(f"EC2: {exc.__class__.__name__}: {exc}")

    try:
        s3 = client("s3")
        response = s3.list_buckets()
        result["s3"] = [{"name": b["Name"], "created": b.get("CreationDate").date().isoformat() if b.get("CreationDate") else None}
                        for b in response.get("Buckets", [])]
    except (BotoCoreError, ClientError) as exc:
        result["warnings"].append(f"S3: {exc.__class__.__name__}: {exc}")

    try:
        cw = client("cloudwatch")
        paginator = cw.get_paginator("describe_alarms")
        for page in paginator.paginate():
            for alarm in page.get("MetricAlarms", []):
                result["alarms"].append({
                    "name": alarm.get("AlarmName"),
                    "state": alarm.get("StateValue", "UNKNOWN"),
                    "reason": alarm.get("StateReason", ""),
                })
    except (BotoCoreError, ClientError) as exc:
        result["warnings"].append(f"CloudWatch: {exc.__class__.__name__}: {exc}")

    states = [x["state"] for x in result["ec2"]]
    alarm_states = [x["state"] for x in result["alarms"]]
    result["summary"] = {
        "ec2_total": len(states),
        "ec2_running": states.count("running"),
        "ec2_stopped": states.count("stopped"),
        "s3_buckets": len(result["s3"]),
        "alarms_in_alarm": alarm_states.count("ALARM"),
        "alarms_ok": alarm_states.count("OK"),
    }
    return result

def get_dashboard():
    return _demo_data() if settings.demo_mode else collect_live_data()
