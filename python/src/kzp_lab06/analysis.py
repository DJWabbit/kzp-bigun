"""Обчислення над записами складу: відбір, множина виробників і агрегати."""


def find_deficit_parts(
    records: list[dict[str, object]], threshold: int = 10
) -> list[dict[str, object]]:
    """Відбирає запчастини із залишком нижче заданого порогу."""
    return [record for record in records if int(record["quantity"]) < threshold]


def unique_manufacturers(records: list[dict[str, object]]) -> set[str]:
    """Повертає множину унікальних виробників."""
    return {str(record["manufacturer"]) for record in records}


def stock_value_by_manufacturer(records: list[dict[str, object]]) -> dict[str, float]:
    """Обчислює сумарну вартість запасу за кожним виробником у відсортованому порядку."""
    manufacturers = sorted(unique_manufacturers(records))
    return {
        manufacturer: sum(
            int(record["quantity"]) * float(record["price"])
            for record in records
            if record["manufacturer"] == manufacturer
        )
        for manufacturer in manufacturers
    }


def summarize_stock(
    records: list[dict[str, object]],
    *metrics: str,
    threshold: int = 10,
    **labels: str,
) -> dict[str, object]:
    """Формує зведення складу з підтримкою довільних метрик (*args) та підписів (**kwargs)."""
    unknown = sorted(set(labels) - set(metrics))
    if unknown:
        raise ValueError(f"Підпис для невідомої метрики: {unknown[0]}")
    deficit = find_deficit_parts(records, threshold=threshold)
    total_value = sum(int(r["quantity"]) * float(r["price"]) for r in records)
    summary: dict[str, object] = {
        "total_records": len(records),
        "deficit_parts": deficit,
        "manufacturers": unique_manufacturers(records),
        "value_by_manufacturer": stock_value_by_manufacturer(records),
        "total_value": total_value,
    }
    for metric in metrics:
        if metric not in {"quantity", "price", "value"}:
            raise ValueError(f"Невідома метрика: {metric}")
        label = labels.get(metric, metric)
        if metric == "value":
            summary[label] = total_value
        else:
            convert = int if metric == "quantity" else float
            summary[label] = sum(convert(record[metric]) for record in records)
    return summary
