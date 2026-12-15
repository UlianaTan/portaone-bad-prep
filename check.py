"""Локальні перевірки заготовок. Запуск: python3 check.py list."""

import argparse
import runpy
import sqlite3
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LAB = ROOT / "lab"
SQL_EXPECTED = {
    "1": [(103, 1, 120), (101, 1, 60), (104, 2, 60), (107, 3, 60)],
    "2": [("Ada", 3), ("Bohdan", 2), ("Ira", 2), ("Oleh", 0)],
    "3": [("Ada", 2, 180), ("Bohdan", 1, 60), ("Ira", 1, 60), ("Oleh", 0, 0)],
    "4": [("Ada", 1), ("Bohdan", 1), ("Ira", 1)],
    "5": [("Ada", 180, 1), ("Bohdan", 60, 2), ("Ira", 60, 2)],
    "6": [(108, 4, "answered", 15)],
}
LINUX_EXPECTED = {
    "1": "call=102 timeout\ncall=105 timeout\ncall=106 busy\n",
    "2": "2 timeout\n1 busy\n",
    "3": "errors=3\n",
}
PYTHON_CASES = {
    "1": ("count_failures", [
        ((["timeout", "busy", "timeout"],), {"timeout": 2, "busy": 1}),
        (([],), {}),
    ]),
    "2": ("first_duplicate", [
        (([1, 2, 2, 1],), 2), (([],), None), (([1, 2],), None), (([0, 0],), 0),
    ]),
    "3": ("has_pair", [
        (([4, 4], 8), True), (([4], 8), False), (([-2, 7, 1], -1), True),
        (([], 0), False), (([1, 2, 3], 10), False),
    ]),
}


def setup_database(db):
    db.execute("PRAGMA foreign_keys = ON")
    for filename in ("schema.sql", "seed.sql"):
        db.executescript((LAB / filename).read_text())


def expect(actual, expected):
    if actual != expected or type(actual) is not type(expected):
        raise AssertionError(f"очікується {expected!r}, отримано {actual!r}")


def check_sql(directory, number):
    with tempfile.TemporaryDirectory() as scratch:
        db = sqlite3.connect(Path(scratch) / "calls.sqlite3")
        try:
            setup_database(db)
            sql = (directory / "sql" / f"{number}.sql").read_text()
            if number == "6":
                db.executescript(sql)
                expect(db.in_transaction, False)
                query = """SELECT id, customer_id, status, seconds FROM calls
                           WHERE id IN (102, 108) ORDER BY id"""
            else:
                query = sql
            expect(db.execute(query).fetchall(), SQL_EXPECTED[number])
        finally:
            db.close()


def check_linux(directory, number):
    script = directory / f"linux.{number}.sh"
    with tempfile.TemporaryDirectory() as scratch:
        log = Path(scratch) / "calls demo.log"
        log.write_bytes((LAB / "calls.log").read_bytes())
        result = subprocess.run(
            ["bash", str(script), str(log)], cwd=scratch,
            capture_output=True, text=True, timeout=5,
        )
        if result.returncode:
            raise AssertionError(f"код виходу {result.returncode} {result.stderr.strip()}")
        expect(result.stdout, LINUX_EXPECTED[number])
        if number == "3":
            log.write_text("")
            empty = subprocess.run(
                ["bash", str(script), str(log)], cwd=scratch,
                capture_output=True, text=True, timeout=5,
            )
            expect((empty.returncode, empty.stdout), (0, "errors=0\n"))
            invalid = subprocess.run(
                ["bash", str(script), str(log.with_suffix(".missing"))], cwd=scratch,
                capture_output=True, text=True, timeout=5,
            )
            expect((invalid.returncode, invalid.stdout, bool(invalid.stderr)), (2, "", True))


def check_python(directory, number):
    name, cases = PYTHON_CASES[number]
    namespace = runpy.run_path(str(directory / "programming.py"))
    for args, expected in cases:
        expect(namespace[name](*args), expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("selection", nargs="?", help="list, demo, linux, sql, python або sql.1 тощо")
    parser.add_argument("--solutions", action="store_true")
    args = parser.parse_args()
    groups = {
        "linux": (check_linux, LINUX_EXPECTED),
        "sql": (check_sql, SQL_EXPECTED),
        "python": (check_python, PYTHON_CASES),
    }
    checks = {
        f"{group}.{number}": (checker, number)
        for group, (checker, cases) in groups.items()
        for number in cases
    }
    if args.selection == "list":
        print("\n".join(checks))
        return 0
    if args.selection == "demo":
        db = sqlite3.connect(":memory:")
        try:
            setup_database(db)
            for row in db.execute("SELECT * FROM customers ORDER BY id"):
                print(*row)
        finally:
            db.close()
        return 0

    chosen = [
        key for key in checks
        if args.selection is None or key == args.selection or key.split(".")[0] == args.selection
    ]
    if not chosen:
        parser.error("Невідома вправа. Доступні номери: python3 check.py list")

    directory = ROOT / ("solutions" if args.solutions else "exercises")
    passed = 0
    for key in chosen:
        checker, number = checks[key]
        try:
            checker(directory, number)
        except Exception as error:
            print(f"FAIL {key} · {error or type(error).__name__}")
        else:
            print(f"PASS {key}")
            passed += 1
    print(f"Готово {passed}/{len(chosen)}")
    return int(passed != len(chosen))


if __name__ == "__main__":
    raise SystemExit(main())
