# Django locking order test

Based on Django ticket #27193: https://code.djangoproject.com/ticket/27193

As you can see in `testapp/tests.py` when you add `order_by('id')` there is no deadlock.

## Test results
```bash
$ python .\manage.py test testapp.tests
```

<details>
  <summary>Test results</summary>

```bash
Found 4 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
Errors occurred (possibly deadlocks): 9
  - deadlock detected
DETAIL:  Process 1289 waits for ShareLock on transaction 3718; blocked by process 1285.
Process 1285 waits for ShareLock on transaction 3719; blocked by process 1289.
HINT:  See server log for query details.
CONTEXT:  while locking tuple (8,165) in relation "auth_group"

  - deadlock detected
DETAIL:  Process 1282 waits for ShareLock on transaction 3717; blocked by process 1286.
Process 1286 waits for ShareLock on transaction 3720; blocked by process 1284.
Process 1284 waits for AccessExclusiveLock on tuple (13,10) of relation 18306 of database 18282; blocked by process 1282.
HINT:  See server log for query details.
CONTEXT:  while locking tuple (13,10) in relation "auth_group"

  - deadlock detected
DETAIL:  Process 1284 waits for ShareLock on transaction 3717; blocked by process 1286.
Process 1286 waits for ShareLock on transaction 3720; blocked by process 1284.
HINT:  See server log for query details.
CONTEXT:  while locking tuple (13,10) in relation "auth_group"

  - deadlock detected
DETAIL:  Process 1285 waits for ShareLock on transaction 3717; blocked by process 1286.
Process 1286 waits for ShareLock on transaction 3721; blocked by process 1285.
HINT:  See server log for query details.
CONTEXT:  while locking tuple (9,113) in relation "auth_group"

  - deadlock detected
DETAIL:  Process 1283 waits for ShareLock on transaction 3715; blocked by process 1288.
Process 1288 waits for ShareLock on transaction 3722; blocked by process 1286.
Process 1286 waits for AccessExclusiveLock on tuple (13,26) of relation 18306 of database 18282; blocked by process 1283.
HINT:  See server log for query details.
CONTEXT:  while locking tuple (13,26) in relation "auth_group"

FErrors occurred (possibly deadlocks): 8
  - deadlock detected
DETAIL:  Process 1307 waits for ShareLock on transaction 3849; blocked by process 1299.
Process 1299 waits for ShareLock on transaction 3850; blocked by process 1307.
HINT:  See server log for query details.
CONTEXT:  while locking tuple (6,33) in relation "auth_group"

  - deadlock detected
DETAIL:  Process 1301 waits for ShareLock on transaction 3851; blocked by process 1300.
Process 1300 waits for ShareLock on transaction 3852; blocked by process 1308.
Process 1308 waits for AccessExclusiveLock on tuple (6,35) of relation 18306 of database 18282; blocked by process 1301.
HINT:  See server log for query details.
CONTEXT:  while locking tuple (6,35) in relation "auth_group"

  - deadlock detected
DETAIL:  Process 1308 waits for ShareLock on transaction 3851; blocked by process 1300.
Process 1300 waits for ShareLock on transaction 3852; blocked by process 1308.
HINT:  See server log for query details.
CONTEXT:  while locking tuple (6,35) in relation "auth_group"

  - deadlock detected
DETAIL:  Process 1302 waits for ShareLock on transaction 3854; blocked by process 1299.
Process 1299 waits for AccessExclusiveLock on tuple (6,37) of relation 18306 of database 18282; blocked by process 1304.
Process 1304 waits for ShareLock on transaction 3853; blocked by process 1302.
HINT:  See server log for query details.
CONTEXT:  while locking tuple (3,7) in relation "auth_group"

  - deadlock detected
DETAIL:  Process 1300 waits for ShareLock on transaction 3854; blocked by process 1299.
Process 1299 waits for ShareLock on transaction 3855; blocked by process 1304.
Process 1304 waits for AccessExclusiveLock on tuple (3,7) of relation 18306 of database 18282; blocked by process 1300.
HINT:  See server log for query details.
CONTEXT:  while locking tuple (3,7) in relation "auth_group"

F..
======================================================================
FAIL: test_without_order_by_parallel (testapp.tests.FailingTests.test_without_order_by_parallel)
Test WITHOUT order_by in parallel - may cause deadlocks.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\temp\django-locking-order-test\testapp\tests.py", line 124, in test_without_order_by_parallel
    self.assertEqual(
AssertionError: 9 != 0 : Got errors when running test_without_order_by_parallel

======================================================================
FAIL: test_without_order_by_parallel2 (testapp.tests.FailingTests.test_without_order_by_parallel2)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\temp\django-locking-order-test\testapp\tests.py", line 142, in test_without_order_by_parallel2
    self.assertEqual(
AssertionError: 8 != 0 : Got errors when running test_without_order_by_parallel

----------------------------------------------------------------------
Ran 4 tests in 91.731s

FAILED (failures=2)
Destroying test database for alias 'default'...
```
</details>

## Setup

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1  # Windows PowerShell
# or: source .venv/bin/activate  # macOS/Linux

pip install -r requirements.txt

# Start postgres database
docker-compose up -d

# Run migrations
python manage.py migrate

# Run tests
python manage.py test
# 2 tests will fail and 2 will pass
```

## TLDR

Use `order_by('..')` when you are using `select_for_update()` to prevent deadlocks.
