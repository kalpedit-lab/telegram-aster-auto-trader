
def calculate_tp_exits(targets):
    """
    TP1: close 50% of original quantity.
    TP2 onward: close 10% each.
    Final target: close all remaining quantity.
    """
    if not targets:
        raise ValueError("At least one target is required")

    if len(targets) > 10:
        raise ValueError("Maximum 10 targets supported")

    exits = []
    remaining = 100.0

    for index, target in enumerate(targets):
        if index == 0:
            percentage = 50.0
        elif index == len(targets) - 1:
            percentage = remaining
        else:
            percentage = min(10.0, remaining)

        exits.append({
            "target_number": index + 1,
            "price": target,
            "close_percent": round(percentage, 4)
        })

        remaining -= percentage

    return exits
