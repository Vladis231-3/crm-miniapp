"""Начисления из правил услуги. Все суммы в целых рублях."""

from dataclasses import dataclass

from .schemas import normalize_split_order


@dataclass(frozen=True)
class PiggyRule:
    mode: str
    value: int
    bank: str
    before_wages: bool = False

    @classmethod
    def from_service(cls, service, group: str):
        mode = getattr(service, "piggy_pay_type", "") or ""
        value = int(getattr(service, "piggy_pay_value", 0) or 0)
        # Стандарт детейлинга всегда считается от базы услуги до зарплаты.
        # Явный процент следует порядку шагов, даже если вручную выбрано 24%.
        before_wages = not mode and group == "detailing"
        if not mode:
            mode, value = "percent", 24 if group in ("wash", "detailing") else 0
        bank = getattr(service, "piggy_target", "") or group
        return cls(mode, value, bank if bank in ("wash", "detailing", "general") else group, before_wages)

    def calculation_base(self, net_price: int, remaining: int) -> int:
        return net_price if self.before_wages else remaining

    def amount(self, base: int, available: int) -> int:
        if self.mode == "percent":
            claimed = (base * self.value + 50) // 100
        elif self.mode == "fixed":
            claimed = self.value
        elif self.mode == "rest":
            claimed = available
        else:
            claimed = 0
        return max(0, min(claimed, available))

    def label(self, base: int) -> str:
        if self.mode == "percent":
            return f"{self.value}% от {base} ₽"
        if self.mode == "fixed":
            return f"Фикс {self.value}₽"
        return "Остаток"


def additional_shares(service, rule: PiggyRule, price: int, paid: int, *, outsourced: bool) -> tuple[int, int, int]:
    """Аутсорс вычитается до распределения. Выплата мастеру зарезервирована до его шага."""
    order = normalize_split_order(getattr(service, "split_order", [])) or ["master", "piggy", "owners"]
    pool = max(0, price)
    reserved = max(0, min(paid, pool))
    if outsourced:
        pool -= reserved
        reserved = 0
    net_price = pool
    piggy = owners = piggy_base = 0
    for step in order:
        if step == "master":
            pool -= reserved
            reserved = 0
        elif step == "piggy":
            piggy_base = rule.calculation_base(net_price, pool)
            piggy = rule.amount(piggy_base, pool - reserved)
            pool -= piggy
        elif step == "owners" and getattr(service, "owner_split_enabled", True) is not False:
            percent = getattr(service, "owner_pay_value", 0) or 0
            owners = (pool * percent + 50) // 100 if getattr(service, "owner_pay_type", "") == "percent" else pool
            owners = min(pool - reserved, max(0, owners))
            pool -= owners
    return piggy, owners, piggy_base
