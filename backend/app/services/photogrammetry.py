"""photogrammetry领域服务"""
from __future__ import annotations
from typing import Any
from app.services.base import BaseModuleService
from app.store import store

class PhotogrammetryService(BaseModuleService):
    MODULE = "photogrammetry"
    ENTITY = "\u91c7\u96c6\u8bb0\u5f55"
    OPERATION_TERM = "\u5ba1\u6838\u5165\u5e93"
    LIST_FIELDS = ["\u91c7\u96c6\u5bf9\u8c61", "\u91c7\u96c6\u65b9\u5f0f", "\u5206\u8fa8\u7387", "\u91c7\u96c6\u65e5\u671f", "\u91c7\u96c6\u4eba\u5458", "\u5f71\u50cf\u7f16\u53f7", "\u5b58\u50a8\u8def\u5f84", "\u91c7\u96c6\u72b6\u6001", "\u5907\u6ce8\u8bf4\u660e"]
    REQUIRED_FIELDS = ["\u91c7\u96c6\u5bf9\u8c61", "\u91c7\u96c6\u65b9\u5f0f", "\u5206\u8fa8\u7387"]
    STATUS_ORDER = ["\u8349\u7a3f", "\u5f85\u5ba1\u6838", "\u5df2\u5165\u5e93", "\u5df2\u5f03\u7528"]
    ACTION_RULES = {"\u5ba1\u6838\u5165\u5e93": "\u5df2\u5165\u5e93", "\u8865\u5145\u91c7\u96c6": "\u8349\u7a3f", "\u6807\u8bb0\u5f03\u7528": "\u5df2\u5f03\u7528"}
    NEGATIVE_ACTIONS = []

    def method_breakdown(self) -> dict[str,int]:
        rows = store.rows(self.MODULE)
        bd: dict[str,int] = {}
        for row in rows:
            m = row.get("采集方式","未标注"); bd[m]=bd.get(m,0)+1
        return dict(sorted(bd.items(),key=lambda kv:-kv[1]))

    def get_by_subject(self, subject:str) -> list[dict[str,Any]]:
        rows = store.rows(self.MODULE)
        return [row for row in rows if subject in str(row.get("采集对象",""))]

    def check_storage_duplicates(self, storage_path:str) -> int:
        rows = store.rows(self.MODULE)
        return sum(1 for row in rows if row.get("存储路径")==storage_path)

    def run_action(self, entry_id:int, action:str) -> tuple:
        entry = store.find(self.MODULE, entry_id)
        if entry is None: return None, f"{self.ENTITY} {entry_id} 不存在或已归档"
        if action == "审核入库":
            path = entry.get("存储路径","")
            if self.check_storage_duplicates(path) > 1:
                return None, f"存储路径「{path}」与已有采集记录冲突请更换路径后重试"
        target = self.ACTION_RULES.get(action)
        if target is None: return None, f"动作「{action}」不属于{self.MODULE}可执行范围"
        entry["status"]=target; entry["pending"]=target!=self.STATUS_ORDER[-1]
        entry["abnormal"]=action in self.NEGATIVE_ACTIONS
        return entry, f"{self.ENTITY}已{action}"
