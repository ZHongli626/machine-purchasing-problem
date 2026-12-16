import argparse
from collections.abc import Sequence


DEFAULT_TOTAL_MACHINES = 9  # 一共几台机器
DEFAULT_BUDGET = 105  # 一共多少钱
DEFAULT_PRICES = (5, 10, 15, 20)  # 机器价格，最多十项，0 表示未使用


def find_solutions(
    allow_zero: bool = False,
    *,
    total_machines: int = DEFAULT_TOTAL_MACHINES,
    budget: int = DEFAULT_BUDGET,
    prices: Sequence[int] = DEFAULT_PRICES,
) -> list[tuple[int, ...]]:
    """Return quantities in input order that use the exact count and budget."""
    if not 1 <= len(prices) <= 10 or any(price < 0 for price in prices):
        raise ValueError("Enter between 1 and 10 nonnegative machine prices.")
    if total_machines < 0 or budget < 0:
        raise ValueError("The total machine count and budget must be nonnegative.")

    # Reserve one of each active type unless zero quantities are allowed.
    active_slots = [slot for slot, price in enumerate(prices) if price > 0]
    active_prices = [prices[slot] for slot in active_slots]
    minimum = 0 if allow_zero else 1
    remaining_machines = total_machines - minimum * len(active_slots)
    remaining_budget = budget - minimum * sum(active_prices)
    quantities = [0] * len(prices)
    solutions: list[tuple[int, ...]] = []
    if remaining_machines < 0 or remaining_budget < 0:
        return solutions

    # Use the cheapest and most expensive remaining types to skip impossible branches.
    price_bounds = [
        (min(active_prices[index:]), max(active_prices[index:]))
        for index in range(len(active_prices))
    ]

    def search(index: int, machines_left: int, budget_left: int) -> None:
        if index == len(active_slots):
            if machines_left == 0 and budget_left == 0:
                solutions.append(tuple(quantities))
            return

        lowest, highest = price_bounds[index]
        if not lowest * machines_left <= budget_left <= highest * machines_left:
            return

        slot = active_slots[index]
        price = active_prices[index]
        if index == len(active_slots) - 1:
            quantities[slot] = minimum + machines_left
            solutions.append(tuple(quantities))
            return

        for extra in range(min(machines_left, budget_left // price) + 1):
            quantities[slot] = minimum + extra
            search(index + 1, machines_left - extra, budget_left - extra * price)

    search(0, remaining_machines, remaining_budget)
    return solutions


def main() -> None:
    parser = argparse.ArgumentParser(description="Find machine purchases that match an exact count and budget.")
    parser.add_argument("--total-machines", type=int, default=DEFAULT_TOTAL_MACHINES)
    parser.add_argument("--budget", type=int, default=DEFAULT_BUDGET)
    parser.add_argument(
        "--prices",
        type=int,
        nargs="+",
        default=DEFAULT_PRICES,
        help="Enter up to 10 prices. Use 0 for an unused slot.",
    )
    parser.add_argument(
        "--allow-zero",
        action="store_true",
        help="Allow buying zero machines from an active price slot.",
    )
    args = parser.parse_args()
    try:
        solutions = find_solutions(
            allow_zero=args.allow_zero,
            total_machines=args.total_machines,
            budget=args.budget,
            prices=args.prices,
        )
    except ValueError as error:
        parser.error(str(error))

    columns = ", ".join(f"x{index}" for index in range(1, len(args.prices) + 1))
    print(f"({columns})")
    for solution in solutions:
        print(solution)
    print(f"Total solutions: {len(solutions)}")


if __name__ == "__main__":
    main()
