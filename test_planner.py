import unittest
if __package__:
    from . import plan_tables
else:
    from planner import plan_tables


class PlannerTests(unittest.TestCase):
    def test_preserves_assignment(self):
        tables = [{"id": 1, "chairs": 4}, {"id": 2, "chairs": 4}]
        groups = [{"id": "a", "number_of_people": 3, "table_id": 2},
                  {"id": "b", "number_of_people": 2}]
        result = plan_tables(groups, tables)
        self.assertEqual(result["assignments"], {"a": 2, "b": 1})
        self.assertEqual(result["moved"], [])
        self.assertTrue(result["optimal"])
        self.assertNotIn("occupied", tables[0])

    def test_rearranges_to_seat_all(self):
        tables = [{"id": 1, "chairs": 6}, {"id": 2, "chairs": 4}]
        groups = [{"id": "a", "number_of_people": 4, "table_id": 1},
                  {"id": "b", "number_of_people": 6}]
        result = plan_tables(groups, tables)
        self.assertEqual(result["assignments"], {"a": 2, "b": 1})
        self.assertEqual(result["moved"], ["a"])

    def test_shared_and_unavailable(self):
        tables = [{"id": 1, "chairs": 6}, {"id": 2, "chairs": 8}]
        groups = [{"id": str(i), "number_of_people": 3} for i in range(3)]
        result = plan_tables(groups, tables, unavailable=[2])
        self.assertEqual(len(result["unassigned"]), 1)
        self.assertEqual(next(t for t in result["tables"] if t["id"] == 1)["occupied"], 6)
        self.assertFalse(next(t for t in result["tables"] if t["id"] == 2)["available"])

    def test_room_and_table_priorities_override_default_order(self):
        tables = [
            {
                "id": 1,
                "room": "bar",
                "chairs": 10,
                "room_priority": 1,
                "table_priority": 0,
            },
            {
                "id": 2,
                "room": "salone",
                "chairs": 4,
                "room_priority": 0,
                "table_priority": 0,
            },
            {
                "id": 3,
                "room": "salone",
                "chairs": 8,
                "room_priority": 0,
                "table_priority": 1,
            },
        ]
        result = plan_tables([{"id": "a", "number_of_people": 3}], tables)
        self.assertEqual(result["assignments"], {"a": 2})

    def test_invalid_priorities(self):
        with self.assertRaises(ValueError):
            plan_tables(
                [{"id": "a", "number_of_people": 2}],
                [{"id": 1, "chairs": 4, "table_priority": -1}],
            )

    def test_invalid_and_budget(self):
        with self.assertRaises(ValueError):
            plan_tables([{"id": "a", "number_of_people": 0}])
        result = plan_tables([{"id": "a", "number_of_people": 4},
                              {"id": "b", "number_of_people": 3}],
                             [{"id": 1, "chairs": 4}, {"id": 2, "chairs": 3}], max_states=1)
        self.assertFalse(result["optimal"])


if __name__ == "__main__":
    unittest.main()
