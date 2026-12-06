"""Аналіз складу над об'єктами через спільний протокол без перевірок підтипу."""

from collections.abc import Iterable, Sequence

from .models import Part, StockSummary, ValuablePart


def find_deficit_parts(parts: Iterable[Part], threshold: int = 10) -> list[Part]:
    """Відбирає запчастини із залишком нижче заданого порогу у стабільному порядку."""
    selected = [part for part in parts if part.quantity < threshold]
    return sorted(selected, key=Part.sort_key)


def unique_manufacturers(parts: Iterable[ValuablePart]) -> set[str]:
    """Повертає множину унікальних виробників через спільний протокол."""
    return {part.manufacturer for part in parts}


def stock_value_by_manufacturer(parts: Iterable[ValuablePart]) -> dict[str, float]:
    """Обчислює базову вартість запасу за кожним виробником у відсортованому порядку."""
    items = list(parts)
    manufacturers = sorted(unique_manufacturers(items))
    return {
        manufacturer: sum(part.base_value() for part in items if part.manufacturer == manufacturer)
        for manufacturer in manufacturers
    }


def weighted_value_by_manufacturer(parts: Iterable[ValuablePart]) -> dict[str, float]:
    """Обчислює оціночну (поліморфну) вартість запасу за кожним виробником."""
    items = list(parts)
    manufacturers = sorted(unique_manufacturers(items))
    return {
        manufacturer: sum(part.stock_value() for part in items if part.manufacturer == manufacturer)
        for manufacturer in manufacturers
    }


def summarize_stock(
    parts: Sequence[Part],
    *metrics: str,
    threshold: int = 10,
    **labels: str,
) -> StockSummary:
    """Формує незмінний підсумок складу з поліморфною оцінкою запасу.

    Підпис з ``labels`` дозволено лише для метрики, переданої в ``metrics``.
    """
    allowed_metrics = {"quantity", "price", "value", "weighted_value"}
    unknown_labels = set(labels) - set(metrics)
    if unknown_labels:
        unknown = ", ".join(sorted(unknown_labels))
        raise ValueError(f"Невідомі підписи метрик: {unknown}")

    deficit = tuple(find_deficit_parts(parts, threshold=threshold))
    manufacturers = tuple(sorted(unique_manufacturers(parts)))
    by_manufacturer = tuple(stock_value_by_manufacturer(parts).items())
    total_value = sum(part.base_value() for part in parts)
    weighted_value = sum(part.stock_value() for part in parts)

    computed_metrics: list[tuple[str, float]] = []
    for metric in metrics:
        if metric not in allowed_metrics:
            raise ValueError(f"Невідома метрика: {metric}")
        label = labels.get(metric, metric)
        val: float
        if metric == "value":
            val = float(total_value)
        elif metric == "weighted_value":
            val = float(weighted_value)
        elif metric == "quantity":
            # Кількість лишається цілим числом, як і в моделі.
            val = sum(part.quantity for part in parts)
        else:
            val = float(sum(part.price for part in parts))
        computed_metrics.append((label, val))

    return StockSummary(
        total_records=len(parts),
        threshold=threshold,
        deficit_parts=deficit,
        manufacturers=manufacturers,
        value_by_manufacturer=by_manufacturer,
        total_value=total_value,
        weighted_value=weighted_value,
        extra_metrics=tuple(computed_metrics),
    )
