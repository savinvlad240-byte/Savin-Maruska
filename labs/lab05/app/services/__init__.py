from app.support.types import CheckResult
from app.domain.acceptance import MerchantAcceptanceRule

class LegacyAdapter(MerchantAcceptanceRule):
    def __init__(self, legacy_filter):
        self._legacy_filter = legacy_filter

    def check(self, item, ctx):
        if self._legacy_filter.is_blocked(item.category):
            return CheckResult(False, "MERCHANT_CATEGORY_DENIED")
        return CheckResult(True)