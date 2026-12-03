from app.support.types import CheckResult, checked, identifier, choice, boolean, date_only
from app.support.types import name as valid_name, country as valid_country
from app.support.errors import DomainError

class Merchant:
    def __init__(self, merchant_id, name, category, country, status="ACTIVE"):
        self._merchant_id = identifier(merchant_id)
        self._name = valid_name(name)
        self._category = choice(category, ('GROCERY', 'RESTAURANT', 'FUEL', 'TRAVEL', 'GAMBLING', 'OTHER'))
        self._country = valid_country(country)
        self._status = status

    @property
    def merchant_id(self):
        return self._merchant_id

    @property
    def name(self):
        return self._name

    @property
    def category(self):
        return self._category

    @property
    def country(self):
        return self._country

    @property
    def status(self):
        return self._status

    def suspend(self):
        if self.status not in ('ACTIVE',):
            raise DomainError("INVALID_STATE")
        self._status = "SUSPENDED"

    def activate(self):
        if self.status not in ('SUSPENDED',):
            raise DomainError("INVALID_STATE")
        self._status = "ACTIVE"

    def set_suspend(self, value: bool):
        if value is True:
            self.suspend()
        elif value is False:
            self.activate()

    def close(self):
        if self.status not in ('ACTIVE', 'SUSPENDED'):
            raise DomainError("INVALID_STATE")
        self._status = "CLOSED"

    def availability(self):
        if self.status == 'ACTIVE':
            return CheckResult(True)
        if self.status == 'NEW':
            return CheckResult(False, 'MERCHANT_NOT_ACTIVE')
        return CheckResult(False, 'MERCHANT_' + self.status)

    def rename(self, new_name):
        self._name = valid_name(new_name)

    def describe(self):
        return f"{self.merchant_id}:{self.name}:{self.category}:{self.status}"

    def is_domestic(self, home_country):
        return self.country == valid_country(home_country)