from app.support.types import CheckResult, checked
from abc import ABC, abstractmethod
from app.support.types import CheckResult, checked, identifier, choice, boolean, date_only, Repository
from app.support.types import name as valid_name, country as valid_country
from app.support.errors import DomainError

class MerchantAcceptanceRule(ABC):
    @abstractmethod
    def check(self, entity, context):
        raise NotImplementedError

class RestrictedCategoryRule(MerchantAcceptanceRule):
    def __init__(self, values):
        self._values = frozenset(values)
        for value in self._values:
            choice(value, ('GROCERY', 'RESTAURANT', 'FUEL', 'TRAVEL', 'GAMBLING', 'OTHER'), "INVALID_CONFIG")

    def check(self, entity, context):
        if entity.category in self._values:
            return CheckResult(False, 'MERCHANT_CATEGORY_DENIED')
        return CheckResult(True)

class AcceptedChannelRule(MerchantAcceptanceRule):
    def __init__(self, values):
        self._values = frozenset(values)
        for value in self._values:
            choice(value, ('POS', 'ONLINE'), "INVALID_CONFIG")

    def check(self, entity, context):
        if context.channel not in self._values:
            return CheckResult(False, 'MERCHANT_CHANNEL_DENIED')
        return CheckResult(True)

class AllowedMerchantCountryRule(MerchantAcceptanceRule):
    def __init__(self, countries):
        self._countries = frozenset(valid_country(value) for value in countries)

    def check(self, entity, context):
        if entity.country in self._countries:
            return CheckResult(True)
        return CheckResult(False, 'MERCHANT_COUNTRY_DENIED')

class AcceptanceRuleGroup(MerchantAcceptanceRule):
    def __init__(self, rules):
        self._rules = tuple(rules)
        for rule in self._rules:
            if not isinstance(rule, MerchantAcceptanceRule):
                raise DomainError("INVALID_CONFIG")

    def check(self, entity, context):
        for rule in self._rules:
            result = rule.check(entity, context)
            if not isinstance(result, CheckResult):
                raise DomainError("INVALID_RESULT")
            if not result.allowed:
                return result
        return CheckResult(True)

class CountryChannelRule(MerchantAcceptanceRule):
    def __init__(self, country_code, blocked_channels):
        self._country = valid_country(country_code)
        self._blocked = frozenset(blocked_channels)
        for ch in self._blocked:
            choice(ch, ('POS', 'ONLINE'), "INVALID_CONFIG")

    def check(self, entity, context):
        if entity.country == self._country and context.channel in self._blocked:
            return CheckResult(False, 'COUNTRY_CHANNEL_DENIED')
        return CheckResult(True)