"""missing_recheck领域服务：缺件重核清单。

影像采集记录没有文件可取时，档案归档借本清单受理后续补证：
- 缺件类别区分「原图尚待找回」与「本轮需要重新采集」；
- 确认恢复前核对文物、具体视角和对应采集记录；
- 其他文物的同名文件属于越权引用，登记与确认两个环节都拒绝；
- 确认找到影像后回写采集待办，档案归档才能继续办理。
"""
from __future__ import annotations

import posixpath
from typing import Any

from app.services.base import BaseModuleService
from app.store import store

RECOVER_ORIGINAL = "原图尚待找回"
RECAPTURE = "本轮需要重新采集"


class MissingRecheckService(BaseModuleService):
    MODULE = "missing_recheck"
    ENTITY = "重核单"
    OPERATION_TERM = "确认恢复"
    LIST_FIELDS = ["采集对象", "缺失视角", "缺件类别", "补报路径", "补报来源", "受理状态", "备注说明"]
    REQUIRED_FIELDS = ["采集对象", "缺失视角", "缺件类别"]
    STATUS_ORDER = ["待受理", "补证中", "已退回", "已恢复"]
    ACTION_RULES = {"受理补证": "补证中", "确认恢复": "已恢复", "退回补证": "已退回"}
    NEGATIVE_ACTIONS = ["退回补证"]
    CATEGORIES = (RECOVER_ORIGINAL, RECAPTURE)

    @staticmethod
    def subject_of(relic: str, view: str) -> str:
        """采集记录里「采集对象」的约定写法：文物-视角。"""
        return f"{relic}-{view}"

    def _find_capture(self, subject: str) -> dict[str, Any] | None:
        for row in store.rows("photogrammetry"):
            if row.get("采集对象") == subject:
                return row
        return None

    def _foreign_holder(self, path: str, subject: str) -> dict[str, Any] | None:
        """补报路径若被其他文物的采集记录占用，即为同名文件的越权引用。"""
        if not path:
            return None
        for row in store.rows("photogrammetry"):
            if row.get("存储路径") == path and row.get("采集对象") != subject:
                return row
        return None

    def _foreign_rejection(self, path: str, subject: str) -> str | None:
        holder = self._foreign_holder(path, subject)
        if holder is None:
            return None
        other = str(holder.get("采集对象", "")).split("-")[0]
        return (f"补报路径「{path}」是其他文物「{other}」的同名文件，"
                f"越权引用已拒绝")

    def validate_entry(self, values: dict[str, Any]) -> str | None:
        category = str(values.get("缺件类别") or "").strip()
        if category and category not in self.CATEGORIES:
            return f"缺件类别须为「{RECOVER_ORIGINAL}」或「{RECAPTURE}」"
        relic = str(values.get("采集对象") or "").strip()
        view = str(values.get("缺失视角") or "").strip()
        path = str(values.get("补报路径") or "").strip()
        if relic and view and path:
            rejection = self._foreign_rejection(path, self.subject_of(relic, view))
            if rejection:
                return rejection
        return None

    def create_entry(self, values: dict[str, Any]) -> tuple:
        entry, missing = super().create_entry(values)
        if entry is not None and not str(entry.get("受理状态") or "").strip():
            entry["受理状态"] = entry["status"]
        return entry, missing

    def run_action(self, entry_id: int, action: str) -> tuple:
        entry = store.find(self.MODULE, entry_id)
        if entry is None:
            return None, f"{self.ENTITY} {entry_id} 不存在或已归档"
        if action != "确认恢复":
            return super().run_action(entry_id, action)

        relic = str(entry.get("采集对象", ""))
        view = str(entry.get("缺失视角", ""))
        subject = self.subject_of(relic, view)
        capture = self._find_capture(subject)
        if capture is None:
            return None, f"未找到「{subject}」对应的采集记录，无法核对补报影像"
        path = str(entry.get("补报路径") or "").strip()
        if not path:
            return None, "尚未补报佐证路径，无法确认恢复"

        rejection = self._foreign_rejection(path, subject)
        if rejection:
            entry["status"] = "已退回"
            entry["受理状态"] = "已退回"
            entry["pending"] = False
            entry["abnormal"] = True
            entry["备注说明"] = rejection
            return None, rejection

        expected_name = posixpath.basename(str(capture.get("存储路径", "")))
        backup_name = posixpath.basename(path)
        if expected_name and backup_name != expected_name:
            return None, (f"补报文件「{backup_name}」与采集记录「{subject}」"
                          f"登记的文件「{expected_name}」不符，请核对后再报")

        # 确认找到影像：回写采集待办，档案归档可凭此继续办理。
        capture["存储路径"] = path
        capture["status"] = "已入库"
        capture["pending"] = True
        capture["abnormal"] = False
        capture["采集状态"] = "备份已核验收讫"
        capture["备注说明"] = f"异地备份「{path}」已核验收讫，待归档"
        entry["status"] = "已恢复"
        entry["受理状态"] = "已恢复"
        entry["pending"] = False
        entry["abnormal"] = False
        entry["备注说明"] = f"已核对{relic}{view}影像与采集记录，恢复归档依据"
        # 同一文物同一视角的其他在办重核单一并销单，空态说明保持一致。
        for row in self.open_items():
            if (row.get("采集对象") == relic and row.get("缺失视角") == view
                    and row.get("id") != entry.get("id")):
                row["status"] = "已恢复"
                row["受理状态"] = "已恢复"
                row["pending"] = False
                row["备注说明"] = f"同一缺件已由补报「{path}」核验收讫"
        return entry, f"{self.ENTITY}已确认恢复，影像已回写采集待办"

    def open_items(self) -> list[dict[str, Any]]:
        return [row for row in store.rows(self.MODULE)
                if row.get("status") in ("待受理", "补证中")]

    def empty_state_explanation(self) -> dict[str, Any]:
        """档案归档空态说明：按缺件类别解释为什么无档可归。"""
        recover: list[str] = []
        recapture: list[str] = []
        for row in self.open_items():
            label = f"{row.get('采集对象', '')}-{row.get('缺失视角', '')}"
            if row.get("缺件类别") == RECOVER_ORIGINAL:
                recover.append(label)
            elif row.get("缺件类别") == RECAPTURE:
                recapture.append(label)
        parts = []
        if recover:
            parts.append(f"{RECOVER_ORIGINAL}：{'、'.join(recover)}")
        if recapture:
            parts.append(f"{RECAPTURE}：{'、'.join(recapture)}")
        message = "；".join(parts) if parts else "当前没有待重核的缺件"
        return {
            "module": "archive_doc",
            "has_open_rechecks": bool(parts),
            RECOVER_ORIGINAL: recover,
            RECAPTURE: recapture,
            "message": message,
        }
