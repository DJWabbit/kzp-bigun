"""Об'єктна модель складу: автозапчастини, підтипи, протокол і підсумок."""

from dataclasses import dataclass
import math
from typing import Protocol


class ValuablePart(Protocol):
    """Протокол автозапчастини зі спільною операцією оцінки вартості запасу."""

    @property
    def article(self) -> str:
        """Повертає артикул деталі."""
        ...

    @property
    def name(self) -> str:
        """Повертає назву деталі."""
        ...

    @property
    def manufacturer(self) -> str:
        """Повертає виробника деталі."""
        ...

    @property
    def quantity(self) -> int:
        """Повертає кількість одиниць на складі."""
        ...

    @property
    def price(self) -> float:
        """Повертає ціну за одиницю."""
        ...

    def base_value(self) -> float:
        """Обчислює базову облікову вартість запасу."""
        ...

    def stock_value(self) -> float:
        """Обчислює оціночну вартість запасу з урахуванням підтипу."""
        ...


class Part:
    """Базова сутність автозапчастини з інкапсульованим станом та валідацією."""

    def __init__(
        self,
        article: str,
        name: str,
        quantity: int,
        price: float,
        manufacturer: str,
    ) -> None:
        """Створює деталь; кожне значення перевіряє відповідний setter."""
        self.article = article
        self.name = name
        self.quantity = quantity
        self.price = price
        self.manufacturer = manufacturer

    @property
    def article(self) -> str:
        """Повертає артикул деталі."""
        return self._article

    @article.setter
    def article(self, value: str) -> None:
        """Встановлює непорожній артикул без пробілів на краях."""
        cleaned = value.strip() if isinstance(value, str) else ""
        if not cleaned:
            raise ValueError("поле article не може бути порожнім")
        self._article = cleaned

    @property
    def name(self) -> str:
        """Повертає назву деталі."""
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        """Встановлює непорожню назву без пробілів на краях."""
        cleaned = value.strip() if isinstance(value, str) else ""
        if not cleaned:
            raise ValueError("поле name не може бути порожнім")
        self._name = cleaned

    @property
    def manufacturer(self) -> str:
        """Повертає виробника деталі."""
        return self._manufacturer

    @manufacturer.setter
    def manufacturer(self, value: str) -> None:
        """Встановлює непорожню назву виробника без пробілів на краях."""
        cleaned = value.strip() if isinstance(value, str) else ""
        if not cleaned:
            raise ValueError("поле manufacturer не може бути порожнім")
        self._manufacturer = cleaned

    @property
    def quantity(self) -> int:
        """Повертає кількість одиниць на складі."""
        return self._quantity

    @quantity.setter
    def quantity(self, value: int) -> None:
        """Встановлює цілу невід'ємну кількість; bool не вважається числом."""
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("поле quantity має бути цілим числом")
        if value < 0:
            raise ValueError("поле quantity не може бути від'ємним")
        self._quantity = value

    @property
    def price(self) -> float:
        """Повертає ціну за одиницю."""
        return self._price

    @price.setter
    def price(self, value: float) -> None:
        """Встановлює скінченну невід'ємну ціну та зберігає її як float."""
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("поле price має бути числом")
        numeric = float(value)
        if not math.isfinite(numeric):
            raise ValueError("поле price має бути скінченним числом")
        if numeric < 0:
            raise ValueError("поле price не може бути від'ємним")
        self._price = numeric

    def base_value(self) -> float:
        """Повертає базову облікову вартість запасу без коефіцієнта підтипу."""
        return self.quantity * self.price

    def stock_value(self) -> float:
        """Повертає оціночну вартість запасу з урахуванням підтипу деталі."""
        raise NotImplementedError("Підтипи мають реалізувати метод stock_value()")

    def sort_key(self) -> tuple[str, str]:
        """Повертає ключ детермінованого сортування деталей."""
        return (self.article, self.name)

    def __str__(self) -> str:
        """Повертає коротке подання деталі для читача."""
        return (
            f"{self.article} — {self.name} ({self.manufacturer}): "
            f"{self.quantity} шт. × {self.price:.2f}"
        )

    def __repr__(self) -> str:
        """Повертає діагностичне подання з назвою підтипу та всіма полями."""
        return (
            f"{type(self).__name__}(article={self.article!r}, name={self.name!r}, "
            f"quantity={self.quantity!r}, price={self.price!r}, "
            f"manufacturer={self.manufacturer!r})"
        )

    def __eq__(self, other: object) -> bool:
        """Порівнює деталі одного підтипу за всіма полями."""
        if type(self) is not type(other):
            return NotImplemented
        return (
            self.article,
            self.name,
            self.quantity,
            self.price,
            self.manufacturer,
        ) == (
            other.article,
            other.name,
            other.quantity,
            other.price,
            other.manufacturer,
        )


class OriginalPart(Part):
    """Оригінальна автозапчастина з коефіцієнтом оцінки запасу 1.0."""

    COEFFICIENT = 1.0

    def stock_value(self) -> float:
        """Повертає оціночну вартість запасу оригінальної деталі."""
        return self.base_value() * self.COEFFICIENT


class ReplacementPart(Part):
    """Замінник (аналог) автозапчастини з коефіцієнтом оцінки запасу 0.85."""

    COEFFICIENT = 0.85

    def stock_value(self) -> float:
        """Повертає оціночну вартість запасу замінника."""
        return self.base_value() * self.COEFFICIENT


@dataclass(frozen=True)
class StockSummary:
    """Незмінний підсумок аналізу складу автозапчастин."""

    total_records: int
    threshold: int
    deficit_parts: tuple[Part, ...]
    manufacturers: tuple[str, ...]
    value_by_manufacturer: tuple[tuple[str, float], ...]
    total_value: float
    weighted_value: float
    extra_metrics: tuple[tuple[str, float], ...] = ()
