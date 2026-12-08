"""ATM state and input validation."""

from allocator import allocate


class ValidationError(ValueError):
    """Raised when the inventory or withdrawal amount is invalid."""


def _is_whole_number(value):
    # bool is a subclass of int, so exclude it explicitly.
    return isinstance(value, int) and not isinstance(value, bool)


def validate_inventory(inventory):
    if not isinstance(inventory, dict) or not inventory:
        raise ValidationError("ATM inventory must be a non-empty mapping")
    for denomination, count in inventory.items():
        if not _is_whole_number(denomination) or denomination <= 0:
            raise ValidationError(f"Invalid denomination: {denomination!r}")
        if not _is_whole_number(count) or count < 0:
            raise ValidationError(
                f"Note quantity for {denomination} must be a non-negative "
                f"whole number, got {count!r}"
            )


def validate_amount(amount):
    if not _is_whole_number(amount):
        raise ValidationError(f"Withdrawal amount must be a whole number, got {amount!r}")
    if amount <= 0:
        raise ValidationError("Withdrawal amount must be greater than zero")


class ATM:
    def __init__(self, inventory):
        validate_inventory(inventory)
        self._inventory = dict(inventory)  # copy: caller cannot mutate our state

    @property
    def inventory(self):
        """A copy of the current inventory."""
        return dict(self._inventory)

    def dispense(self, amount):
        """Withdraw `amount` using the fewest notes.

        Returns {denomination: count} and updates the inventory, or returns
        None and leaves it unchanged if the exact amount cannot be made.
        Raises ValidationError for an invalid amount.
        """
        validate_amount(amount)
        notes = allocate(self._inventory, amount)
        if notes is None:
            return None
        # Update only after the full amount has been allocated.
        for denomination, count in notes.items():
            self._inventory[denomination] -= count
        return notes
