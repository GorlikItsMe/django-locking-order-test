"""
Test case for Django ticket #27193: ORDER BY clause not included in subqueries using select_for_update()

Reference: https://code.djangoproject.com/ticket/27193

Similar to the original ticket example, but with programmatic parallel execution.
"""

from django.db import transaction, connections
from django.contrib.auth.models import Group
from django.db.models import F
from django.test import TransactionTestCase
import threading
from time import sleep
import time
import warnings


def setup():
    """Create test data."""
    for i in range(20):
        Group.objects.get_or_create(name="test_27193_%i" % i)


def test_without_order_by():
    """
    Test WITHOUT order_by - this may cause deadlocks when run concurrently.
    """
    for _ in range(20):
        with transaction.atomic():
            Group.objects.filter(
                id__in=Group.objects.filter(
                    name__startswith="test_27193"
                ).select_for_update()
            ).update(name=F("name"))


def test_with_order_by():
    """
    Test WITH order_by - this should prevent deadlocks when run concurrently.
    Note: Using [1:] slice to prevent Django from clearing the order_by.
    """
    for _ in range(20):
        with transaction.atomic():
            Group.objects.filter(
                id__in=Group.objects.filter(name__startswith="test_27193")
                .select_for_update()
                .order_by("id")
            ).update(name=F("name"))


class TestBase(TransactionTestCase):

    def setUp(self):
        """Set up test data."""
        setup()

    def tearDown(self):
        """Clean up test data."""
        Group.objects.filter(name__startswith="test_27193").delete()

    def run_parallel(self, func, num_threads=20):
        """Run a function in parallel using multiple threads."""
        threads = []
        errors = []
        errors_lock = threading.Lock()

        def run_with_error_capture():
            try:
                func()
            except Exception as e:
                with errors_lock:
                    errors.append(e)
            finally:
                # Close database connections for this thread
                connections.close_all()

        # Start all threads with a small delay to avoid overwhelming the database
        for i in range(num_threads):
            thread = threading.Thread(target=run_with_error_capture)
            threads.append(thread)
            thread.start()
            # Small delay to stagger thread starts
            time.sleep(0.01)

        # Wait for all threads to complete
        for thread in threads:
            thread.join()

        # Close all connections after threads complete
        connections.close_all()
        return errors
    
    def print_errors(self, errors):
        if errors:
            print(f"Errors occurred (possibly deadlocks): {len(errors)}")
            for error in errors[:5]:  # Print first 5 errors
                print(f"  - {error}")


class FailingTests(TestBase):
    """
    Test case similar to Django ticket #27193 example.
    Tests select_for_update with and without order_by in parallel execution.
    """

    def test_without_order_by_parallel(self):
        """
        Test WITHOUT order_by in parallel - may cause deadlocks.
        """

        def query_without_order_by():
            """
            Test WITHOUT order_by - this may cause deadlocks when run concurrently.
            """
            for _ in range(20):
                with transaction.atomic():
                    Group.objects.filter(
                        id__in=Group.objects.filter(name__startswith="test_27193").select_for_update()
                    ).update(name=F("name"))

        errors = self.run_parallel(query_without_order_by, num_threads=10)
        self.print_errors(errors)
        self.assertEqual(
            len(errors), 0, "Got errors when running test_without_order_by_parallel"
        )
        warnings.warn("Didn't get errors when running test_without_order_by_parallel")

    def test_without_order_by_parallel2(self):

        def query_without_order_by2():
            for _ in range(20):
                qs = Group.objects.filter(name__startswith="test_27193")
                with transaction.atomic():
                    for obj in qs.select_for_update():
                        sleep(0.01) # Simulate some work
                        obj.name = F("name")
                        obj.save()

        errors = self.run_parallel(query_without_order_by2, num_threads=10)
        self.print_errors(errors)
        self.assertEqual(
            len(errors), 0, "Got errors when running test_without_order_by_parallel"
        )
        warnings.warn("Didn't get errors when running test_without_order_by_parallel2")


class WorkingTests(TestBase):

    def test_with_order_by_parallel(self):
        """
        Test WITH order_by in parallel - should prevent deadlocks.
        """
        errors = self.run_parallel(test_with_order_by, num_threads=10)
        # With order_by, deadlocks should be prevented
        self.assertEqual(
            len(errors),
            0,
            f"Expected no errors with order_by, but got {len(errors)} errors",
        )

    def test_with_order_by_parallel2(self):

        def query_without_order_by2():
            for _ in range(20):
                qs = Group.objects.filter(name__startswith="test_27193")
                with transaction.atomic():
                    for obj in qs.select_for_update().order_by("id"):
                        sleep(0.01) # Simulate some work
                        obj.name = F("name")
                        obj.save()

        errors = self.run_parallel(query_without_order_by2, num_threads=10)
        self.assertEqual(
            len(errors),
            0,
            f"Expected no errors with order_by, but got {len(errors)} errors",
        )
