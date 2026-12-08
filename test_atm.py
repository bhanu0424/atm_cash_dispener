import random
import unittest
from itertools import product

from allocator import allocate
from atm import ATM, ValidationError
from main import parse_amount, parse_inventory

STANDARD = {500: 8, 200: 10, 100: 20}


class DispenseTests(unittest.TestCase):
    def test_example_from_task(self):
        atm = ATM(STANDARD)
        self.assertEqual(atm.dispense(2700), {500: 5, 200: 1})
        self.assertEqual(atm.inventory, {500: 3, 200: 9, 100: 20})

    def test_greedy_would_fail(self):
        self.assertEqual(ATM({4: 1, 3: 2}).dispense(6), {3: 2})

    def test_greedy_would_use_too_many_notes(self):
        self.assertEqual(ATM({4: 5, 3: 5, 1: 5}).dispense(6), {3: 2})

    def test_respects_limited_inventory(self):
        self.assertEqual(ATM({500: 1, 100: 10}).dispense(1000), {500: 1, 100: 5})

    def test_can_empty_the_atm(self):
        atm = ATM(STANDARD)
        self.assertEqual(atm.dispense(8000), STANDARD)
        self.assertEqual(atm.inventory, {500: 0, 200: 0, 100: 0})
        self.assertIsNone(atm.dispense(100))

    def test_failure_leaves_inventory_unchanged(self):
        atm = ATM(STANDARD)
        for amount in (50, 2750, 8100, 10**12):
            self.assertIsNone(atm.dispense(amount))
            self.assertEqual(atm.inventory, STANDARD)

    def test_caller_cannot_mutate_state(self):
        source = dict(STANDARD)
        atm = ATM(source)
        source[500] = 0
        atm.inventory[200] = 0
        self.assertEqual(atm.inventory, STANDARD)

    def test_matches_brute_force(self):
        rng = random.Random(42)
        for _ in range(500):
            denominations = rng.sample(range(1, 30), rng.randint(1, 4))
            inventory = {d: rng.randint(0, 6) for d in denominations}
            amount = rng.randint(1, 150)

            totals = [
                sum(counts)
                for counts in product(*(range(c + 1) for c in inventory.values()))
                if sum(d * n for d, n in zip(inventory, counts)) == amount
            ]
            result = allocate(inventory, amount)

            if not totals:
                self.assertIsNone(result)
                continue
            self.assertEqual(sum(result.values()), min(totals))
            self.assertEqual(sum(d * n for d, n in result.items()), amount)
            self.assertTrue(all(n <= inventory[d] for d, n in result.items()))


class ValidationTests(unittest.TestCase):
    def test_invalid_amounts(self):
        atm = ATM(STANDARD)
        for amount in (0, -100, "100", 100.5, None, True):
            with self.subTest(amount=amount), self.assertRaises(ValidationError):
                atm.dispense(amount)
        self.assertEqual(atm.inventory, STANDARD)

    def test_invalid_inventories(self):
        cases = ({}, None, {500: -1}, {500: 1.5}, {0: 1}, {-100: 1}, {"500": 1})
        for inventory in cases:
            with self.subTest(inventory=inventory), self.assertRaises(ValidationError):
                ATM(inventory)

    def test_command_line_parsing(self):
        self.assertEqual(parse_inventory("500:8, 200:10"), {500: 8, 200: 10})
        for text in ("500", "a:1", "500:1:2", "500:1,500:2"):
            with self.subTest(text=text), self.assertRaises(ValidationError):
                parse_inventory(text)
        for text in ("abc", "10.5", ""):
            with self.subTest(text=text), self.assertRaises(ValidationError):
                parse_amount(text)


if __name__ == "__main__":
    unittest.main()
