from app.support.types import CheckResult, checked, identifier, choice, boolean, date_only, Repository, MerchantContext
from app.support.types import name as valid_name, country as valid_country
from app.support.errors import DomainError
from app.domain.merchant import Merchant
from app.domain.acceptance import RestrictedCategoryRule, AcceptedChannelRule


class MerchantService:
    def __init__(self, repository, rules=()):
        self._repository = repository
        self._rules = tuple(rules)

    def register(self, entity):
        return self._repository.add(entity)

    def get(self, key):
        return self._repository.get(key)

    def suspend(self, key):
        self.get(key).suspend()

    def activate(self, key):
        self.get(key).activate()

    def close(self, key):
        self.get(key).close()

    def check(self, key, context):
        entity = self.get(key)
        availability_result = entity.availability()

        if not availability_result.allowed:
            return availability_result

        for rule in self._rules:
            result = rule.check(entity, context)

            if result is None:
                raise DomainError("INVALID_RESULT")

            if not result.allowed:
                return result

        return CheckResult(True)

    def check_channels(self, merchant_id, channels):
        results = []
        for channel in channels:
            ctx = MerchantContext(channel=channel)
            results.append((channel, self.check(merchant_id, ctx)))
        return tuple(results)

    def allowed_channels(self, merchant_id, channels):
        checked_channels = self.check_channels(merchant_id, channels)
        return tuple(channel for channel, result in checked_channels if result.allowed)


def make_entity(*args, **kwargs):
    return Merchant(*args, **kwargs)


def invoke(service, method, *args, **kwargs):
    return getattr(service, method)(*args, **kwargs)


def view(entity):
    return {'merchant_id': entity.merchant_id, 'name': entity.name, 'category': entity.category,
            'country': entity.country, 'status': entity.status}