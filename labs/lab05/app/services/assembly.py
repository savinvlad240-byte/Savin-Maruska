from app.services.merchant_service import MerchantService
from app.support.types import Repository
from app.domain.acceptance import RestrictedCategoryRule, AcceptedChannelRule


def build_service(repository=None, rules=None):
    repository = repository if repository is not None else Repository("merchant_id")

    if rules is None:
        rules = (
            RestrictedCategoryRule(frozenset({"GAMBLING"})),
            AcceptedChannelRule(frozenset({"POS", "ONLINE"}))
        )

    return MerchantService(repository, rules)