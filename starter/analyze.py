import copy
import json
from dataclasses import dataclass


class SplitError(ValueError):
    pass


@dataclass
class Cluster:
    key: str
    task_ids: list[str]
    evidence: list[dict]
    hypothesis: str = ""
    split: str = "dev"


def _require_dev(row, where):
    if not isinstance(row, dict) or row.get("split") != "dev":
        raise SplitError(f"{where}: split phải là dev")


def load_dev_trace(path: str) -> list[dict]:
    """Đọc tệp UTF-8 JSONL tại path, trả danh sách object theo thứ tự tệp.

    Bỏ dòng trắng, tệp rỗng cho danh sách rỗng. Một dòng thiếu split hoặc
    có split khác dev làm hỏng cả lượt đọc và gây SplitError. Tệp thiếu gây
    OSError, JSON lỗi gây ValueError. Ví dụ 2 dòng dev và 1 dòng trắng cho 2 row.

    Xem docs/GUIDE.md § CP1, docs/CONTRACTS.md § Tác vụ và trace.
    """
    rows = []
    with open(path, encoding="utf-8") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Dòng {number}: JSON lỗi") from exc
            _require_dev(row, f"Dòng {number}")
            rows.append(row)
    return rows


def _failing_test_events(row):
    """Các event test_result bị trượt của một row, theo thứ tự trace."""
    return [event for event in row.get("events") or []
            if isinstance(event, dict) and event.get("type") == "test_result" and event.get("passed") is False]


def _first_tag(row):
    """Tag lỗi đầu tiên: ưu tiên failed_tags của row, rồi của event trượt đầu tiên."""
    for tags in [row.get("failed_tags")] + [event.get("failed_tags") for event in _failing_test_events(row)]:
        if tags:
            return str(tags[0])
    return None


def cluster_failures(rows: list[dict], min_size: int = 3) -> list[Cluster]:
    """Nhận trace dev và kích thước cụm tối thiểu, trả các Cluster tất định.

    Cụm dùng khóa family:tag đầu tiên, chỉ gồm tác vụ trượt, tính task_id
    duy nhất. Evidence lưu tối thiểu 2 event test_result thật dưới dạng
    {task_id, split, event}. hypothesis ban đầu rỗng. Loại cụm nhỏ hoặc
    thiếu evidence. Từ chối split khác dev bằng SplitError và min_size < 1
    bằng ValueError. Ví dụ 3 tác vụ cùng họ và tag đủ evidence tạo 1 cụm
    với min_size=3, còn 2 tác vụ tạo 0 cụm.

    Xem docs/GUIDE.md § CP1, docs/CONTRACTS.md § Hàm học viên.
    """
    if isinstance(min_size, bool) or not isinstance(min_size, int) or min_size < 1:
        raise ValueError("min_size phải là số nguyên >= 1")
    for index, row in enumerate(rows):
        _require_dev(row, f"Row {index}")

    groups: dict[str, dict] = {}
    for row in rows:
        if row.get("passed") is not False:
            continue
        tag = _first_tag(row)
        if not row.get("family") or tag is None or not row.get("task_id"):
            continue
        group = groups.setdefault(f"{row['family']}:{tag}", {"task_ids": [], "evidence": []})
        task_id = row["task_id"]
        if task_id in group["task_ids"]:
            continue
        group["task_ids"].append(task_id)
        group["evidence"].extend({"task_id": task_id, "split": "dev", "event": copy.deepcopy(event)}
                                 for event in _failing_test_events(row))

    return [Cluster(key=key, task_ids=sorted(group["task_ids"]), evidence=group["evidence"])
            for key, group in sorted(groups.items())
            if len(group["task_ids"]) >= min_size and len(group["evidence"]) >= 2]
