"""领域服务注册表：通用资源路由按模块 key 分派到独立业务服务。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.services.relic_registry import RelicRegistryService
from app.services.condition_eval import ConditionEvalService
from app.services.restoration_plan import RestorationPlanService
from app.services.treatment import TreatmentService
from app.services.material import MaterialService
from app.services.environment import EnvironmentService
from app.services.exhibition import ExhibitionService
from app.services.insurance import InsuranceService
from app.services.transportation import TransportationService
from app.services.photogrammetry import PhotogrammetryService
from app.services.research import ResearchService
from app.services.loan_manage import LoanManageService
from app.services.expert_review import ExpertReviewService
from app.services.archive_doc import ArchiveDocService
from app.services.missing_recheck import MissingRecheckService
from app.services.donation import DonationService
from app.services.internship import InternshipService
from app.services.outreach import OutreachService
from app.services.legal import LegalService
from app.services.funding import FundingService
from app.services.risk_control import RiskControlService

SERVICES: dict[str, BaseModuleService] = {
    "relic_registry": RelicRegistryService(),
    "condition_eval": ConditionEvalService(),
    "restoration_plan": RestorationPlanService(),
    "treatment": TreatmentService(),
    "material": MaterialService(),
    "environment": EnvironmentService(),
    "exhibition": ExhibitionService(),
    "insurance": InsuranceService(),
    "transportation": TransportationService(),
    "photogrammetry": PhotogrammetryService(),
    "research": ResearchService(),
    "loan_manage": LoanManageService(),
    "expert_review": ExpertReviewService(),
    "archive_doc": ArchiveDocService(),
    "missing_recheck": MissingRecheckService(),
    "donation": DonationService(),
    "internship": InternshipService(),
    "outreach": OutreachService(),
    "legal": LegalService(),
    "funding": FundingService(),
    "risk_control": RiskControlService(),
}


def service_for(module: str) -> BaseModuleService | None:
    return SERVICES.get(module)
