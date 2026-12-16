
def calculate_tp_exits(targets):
    if not targets:
        raise ValueError("At least one target is required")

    if len(targets) > 10:
        raise ValueError("Maximum 10 targets supported")

    exits = []
    remaining = 100.0

    for index, target in enumerate(targets):
        if remaining <= 0:
            break

        if len(targets) == 1:
            percentage = 100.0
        elif index == 0:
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

        remaining = round(remaining - percentage, 4)

    return exits
