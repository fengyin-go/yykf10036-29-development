"""archive_doc领域服务：档案归档。

影像档案的归档以影像采集记录为依据：
- 佐证文件路径无法读取时不能完成新入档，记录失败原因并转入「归档暂挂」；
- 暂挂后借缺件重核清单受理补证，影像找回后可按原对象重试办理；
- 已完成的入档保留原来采用的影像编号和用途，旧调阅请求保持有效；
- 只有已归档的档案可以办理调阅。
"""
from __future__ import annotations
from typing import Any
from app.services.base import BaseModuleService
from app.store import store

ARCHIVE_SUSPENDED = "归档暂挂"


class ArchiveDocService(BaseModuleService):
    MODULE = "archive_doc"
    ENTITY = "档案"
    OPERATION_TERM = "审核归档"
    LIST_FIELDS = ["档案编号", "档案类型", "关联文物", "采集视角", "编制日期", "保存期限",
                   "归档人员", "佐证路径", "影像编号", "影像用途", "档案状态", "备注说明"]
    REQUIRED_FIELDS = ["档案编号", "档案类型", "关联文物"]
    STATUS_ORDER = ["草稿", "待审核", ARCHIVE_SUSPENDED, "已归档", "已调阅"]
    ACTION_RULES = {"审核归档": "已归档", "退回补充": "草稿", "办理调阅": "已调阅"}
    NEGATIVE_ACTIONS = []

    def type_breakdown(self) -> dict[str,int]:
        rows = store.rows(self.MODULE)
        bd: dict[str,int] = {}
        for row in rows:
            t = row.get("档案类型","未分类"); bd[t]=bd.get(t,0)+1
        return dict(sorted(bd.items(),key=lambda kv:-kv[1]))

    def get_by_relic(self, relic_name:str) -> list[dict[str,Any]]:
        rows = store.rows(self.MODULE)
        return [row for row in rows if row.get("关联文物")==relic_name]

    def check_retention_expired(self) -> list[dict[str,Any]]:
        rows = store.rows(self.MODULE)
        expired = []
        for row in rows:
            if row.get("status")=="已归档":
                expired.append({"id":row["id"],"archive_no":row.get("档案编号"),"retention":str(row.get("保存期限",""))})
        return expired

    def _captures_for(self, relic: str, view: str) -> list[dict[str, Any]]:
        """核对文物、具体视角，找到对应的影像采集记录。"""
        subject = f"{relic}-{view}"
        return [row for row in store.rows("photogrammetry")
                if row.get("采集对象") == subject]

    def _available_capture(self, relic: str, view: str) -> dict[str, Any] | None:
        for row in self._captures_for(relic, view):
            if row.get("status") == "已入库":
                return row
        return None

    def _suspend(self, entry: dict[str, Any], reason: str) -> tuple:
        """无法取得图像：记录失败原因并暂挂，补证后可按原对象重试。"""
        entry["status"] = ARCHIVE_SUSPENDED
        entry["pending"] = True
        entry["abnormal"] = True
        entry["失败原因"] = reason
        entry["档案状态"] = ARCHIVE_SUSPENDED
        entry["备注说明"] = f"{ARCHIVE_SUSPENDED}：{reason}"
        return None, f"{reason}，已记录失败原因并{ARCHIVE_SUSPENDED}"

    def _writeback_capture(self, capture: dict[str, Any], archive_no: str) -> None:
        """归档结果回写采集待办。"""
        capture["采集状态"] = "已归档"
        capture["pending"] = False
        capture["备注说明"] = f"已归入{archive_no}"

    def run_action(self, entry_id:int, action:str) -> tuple:
        entry = store.find(self.MODULE, entry_id)
        if entry is None: return None, f"{self.ENTITY} {entry_id} 不存在或已归档"
        if action == "审核归档":
            relic = entry.get("关联文物","")
            reg_rows = store.rows("relic_registry")
            if not any(r.get("文物名称")==relic for r in reg_rows):
                return None, f"关联文物「{relic}」在文物登记中不存在请先登记文物"
            view = str(entry.get("采集视角") or "").strip()
            if view:
                captures = self._captures_for(relic, view)
                if not captures:
                    return self._suspend(
                        entry, f"未找到「{relic}-{view}」对应的采集记录，无法核对佐证影像")
                capture = self._available_capture(relic, view)
                if capture is None:
                    path = entry.get("佐证路径") or captures[0].get("存储路径", "")
                    return self._suspend(
                        entry, f"佐证文件路径「{path}」无法读取，{relic}{view}影像暂无法取得")
                # 取得图像：采用采集记录的影像编号，完成新入档并回写采集待办。
                if not str(entry.get("影像编号") or "").strip():
                    entry["影像编号"] = capture.get("影像编号", "")
                if not str(entry.get("影像用途") or "").strip():
                    entry["影像用途"] = "影像存档"
                entry["佐证路径"] = capture.get("存储路径", entry.get("佐证路径", ""))
                entry["失败原因"] = ""
                entry["status"] = "已归档"
                entry["pending"] = True
                entry["abnormal"] = False
                entry["档案状态"] = "已归档"
                entry["备注说明"] = (f"已采用影像{entry['影像编号']}"
                                   f"（{entry['影像用途']}）完成归档")
                self._writeback_capture(capture, str(entry.get("档案编号", "")))
                return entry, (f"{self.ENTITY}已审核归档，采用影像{entry['影像编号']}，"
                               f"归档结果已回写采集待办")
        if action == "办理调阅":
            status = entry.get("status")
            if status == "已调阅":
                return entry, "旧调阅请求保持有效，档案仍为已调阅"
            if status != "已归档":
                return None, f"档案当前状态为「{status}」，未完成归档不能调阅"
        target = self.ACTION_RULES.get(action)
        if target is None: return None, f"动作「{action}」不属于{self.MODULE}可执行范围"
        entry["status"]=target; entry["pending"]=target!=self.STATUS_ORDER[-1]
        entry["abnormal"]=action in self.NEGATIVE_ACTIONS
        if action == "办理调阅":
            entry["档案状态"] = target
        return entry, f"{self.ENTITY}已{action}"
