from importlib.metadata import version

from formatted_autofield import FormattedAutoField
import os
import threading
import time
from datetime import datetime
from django.test import TestCase, TransactionTestCase
from django.test.utils import override_settings
from django.db import connection, connections, transaction
from formatted_autofield.models import Sequence
from .models import (
    SimpleSequenceModel,
    CustomPlaceholderModel,
    YearBasedModel,
    CustomStartModel,
    ManualOverrideModel,
    ConcurrencyTestModel,
    RoutedSequenceModel,
)


class BasicSequencingTest(TestCase):
    """Test Case: Basic Sequencing - Create three objects in a row."""

    def test_sequential_ids(self):
        """
        Expected Outcome: Values: SEQ-001, SEQ-002, SEQ-003
        """
        # Create three objects
        obj1 = SimpleSequenceModel.objects.create(description="First")
        obj2 = SimpleSequenceModel.objects.create(description="Second")
        obj3 = SimpleSequenceModel.objects.create(description="Third")

        # Verify sequential IDs
        self.assertEqual(obj1.order_id, "SEQ-001")
        self.assertEqual(obj2.order_id, "SEQ-002")
        self.assertEqual(obj3.order_id, "SEQ-003")

    def test_sequence_increments_correctly(self):
        """Verify the sequence counter increments properly."""
        # Create initial object
        SimpleSequenceModel.objects.create(description="Test")

        # Check sequence value
        sequence = Sequence.objects.get(key="tests.simplesequencemodel.order_id")
        self.assertEqual(sequence.last_value, 1)

        # Create another object
        SimpleSequenceModel.objects.create(description="Test 2")

        # Check sequence incremented
        sequence.refresh_from_db()
        self.assertEqual(sequence.last_value, 2)


class CustomPlaceholdersTest(TestCase):
    """Test Case: Custom Placeholders - Use a lambda that returns 'ABC'."""

    def test_lambda_placeholder(self):
        """
        Expected Outcome: Value: ABC-001
        """
        obj = CustomPlaceholderModel.objects.create(name="Test Item")
        self.assertEqual(obj.item_code, "ABC-001")

    def test_multiple_with_lambda(self):
        """Test multiple objects with lambda placeholders."""
        obj1 = CustomPlaceholderModel.objects.create(name="Item 1")
        obj2 = CustomPlaceholderModel.objects.create(name="Item 2")
        obj3 = CustomPlaceholderModel.objects.create(name="Item 3")

        self.assertEqual(obj1.item_code, "ABC-001")
        self.assertEqual(obj2.item_code, "ABC-002")
        self.assertEqual(obj3.item_code, "ABC-003")


class FormatValidationTest(TestCase):
    """
    Test Case: Format Validation
    Verify the format string examples from the specification.
    """

    def test_format_simple_seq(self):
        """
        Test: format_string="SEQ-{seq:03d}"
        Creates: SEQ-001, SEQ-002, SEQ-003
        """
        # Using SimpleSequenceModel which has format "SEQ-{seq:03d}"
        obj = SimpleSequenceModel.objects.create(description="Test")
        # Format includes :03d padding
        self.assertTrue(obj.order_id.startswith("SEQ-"))
        self.assertTrue(len(obj.order_id) >= 7)  # SEQ-xxx minimum

    def test_format_year_padded_seq(self):
        """
        Input: format_string="PO-{year}-{seq:05d}", year=2026, seq=7
        Output: "PO-2026-00007"
        """
        # YearBasedModel uses year in format
        # Clear any existing sequences
        Sequence.objects.filter(key="tests.yearbasedmodel.order_number").delete()

        # Set sequence to 6 so next will be 7
        with transaction.atomic():
            Sequence.objects.create(
                key="tests.yearbasedmodel.order_number",
                last_value=6
            )

        obj = YearBasedModel.objects.create(total=100.00)
        current_year = datetime.now().year
        expected = f"PO-{current_year}-00007"
        self.assertEqual(obj.order_number, expected)

    def test_format_with_static_placeholder(self):
        """
        Test format with static placeholder
        Using CustomPlaceholderModel: "{prefix}-{seq:03d}" where prefix=ABC
        """
        obj = CustomPlaceholderModel.objects.create(name="Item")
        self.assertTrue(obj.item_code.startswith("ABC-"))
        # Verify it follows the format
        parts = obj.item_code.split("-")
        self.assertEqual(len(parts), 2)
        self.assertEqual(parts[0], "ABC")


class StartAtParameterTest(TestCase):
    """Test the start_at parameter for custom starting values."""

    def test_custom_start_at_1000(self):
        """Verify sequence starts at 1000 as specified."""
        obj1 = CustomStartModel.objects.create(amount=100.00)
        obj2 = CustomStartModel.objects.create(amount=200.00)

        self.assertEqual(obj1.invoice_number, "INV-1000")
        self.assertEqual(obj2.invoice_number, "INV-1001")


class ManualOverrideTest(TestCase):
    """Test Case: Manual Override - Manually set field value before calling .save()."""

    def test_manual_value_preserved(self):
        """
        Expected Outcome: The manual value is preserved; the auto-increment is skipped.
        """
        # Create object with manual value
        obj = ManualOverrideModel(code="MANUAL-9999", name="Manual Entry")
        obj.save()

        # Verify manual value was preserved
        self.assertEqual(obj.code, "MANUAL-9999")

        # Verify sequence was NOT incremented
        # (sequence should not exist or be at 0)
        try:
            sequence = Sequence.objects.get(key="tests.manualoverridemodel.code")
            self.assertEqual(sequence.last_value, 0)
        except Sequence.DoesNotExist:
            # This is also acceptable - sequence wasn't created
            pass

    def test_auto_generate_after_manual(self):
        """Verify auto-generation works after manual override."""
        # First create with manual value
        ManualOverrideModel.objects.create(code="MANUAL-100", name="Manual")

        # Then create with auto-generation
        auto_obj = ManualOverrideModel.objects.create(name="Auto")

        # Should start from 1 (or start_at value)
        self.assertEqual(auto_obj.code, "CODE-0001")


class UpdateOperationsTest(TestCase):
    """Test that field values remain unchanged during updates."""

    def test_value_unchanged_on_update(self):
        """Verify field value is not changed when updating the model."""
        # Create object
        obj = SimpleSequenceModel.objects.create(description="Original")
        original_id = obj.order_id
        self.assertEqual(original_id, "SEQ-001")

        # Update the object
        obj.description = "Updated"
        obj.save()

        # Verify ID hasn't changed
        self.assertEqual(obj.order_id, original_id)

        # Verify in database
        obj.refresh_from_db()
        self.assertEqual(obj.order_id, original_id)
        self.assertEqual(obj.description, "Updated")



def _ensure_routed_tables_exist():
    for alias in ("default", "routed"):
        with connections[alias].schema_editor() as schema_editor:
            schema_editor.create_model(RoutedSequenceModel)


def _drop_routed_tables():
    for alias in ("default", "routed"):
        with connections[alias].schema_editor() as schema_editor:
            schema_editor.delete_model(RoutedSequenceModel)


def _database_alias_names_distinct():
    return connections["default"].settings_dict["NAME"] != connections["routed"].settings_dict["NAME"]


def _assert_alias_distinct():
    assert _database_alias_names_distinct()
class ConcurrencyTest(TransactionTestCase):
    """Verify PostgreSQL row locking during concurrent identifier allocation."""

    def test_concurrent_creation(self):
        """All contending workers allocate a contiguous identifier range."""
        if connection.vendor != "postgresql":
            self.skipTest("PostgreSQL row locking is required for this concurrency test")

        worker_count = 10
        barrier = threading.Barrier(worker_count)
        created_ids = []
        exceptions = []
        results_lock = threading.Lock()
        previous_pgoptions = os.environ.get("PGOPTIONS")
        os.environ["PGOPTIONS"] = "-c statement_timeout=10000 -c lock_timeout=10000"

        def create_object():
            from django.db import connection as worker_connection

            try:
                worker_connection.close()
                barrier.wait(timeout=10)
                obj = ConcurrencyTestModel.objects.create()
                with results_lock:
                    created_ids.append(obj.ticket_number)
            except Exception as exception:
                with results_lock:
                    exceptions.append(exception)
            finally:
                try:
                    worker_connection.close()
                except Exception as exception:
                    with results_lock:
                        exceptions.append(exception)

        try:
            workers = [
                threading.Thread(target=create_object, daemon=True)
                for _ in range(worker_count)
            ]
            for worker in workers:
                worker.start()

            deadline = time.monotonic() + 30
            for worker in workers:
                worker.join(timeout=max(0, deadline - time.monotonic()))
        finally:
            if previous_pgoptions is None:
                del os.environ["PGOPTIONS"]
            else:
                os.environ["PGOPTIONS"] = previous_pgoptions

        self.assertFalse(
            any(worker.is_alive() for worker in workers),
            "Workers did not finish within the 30-second deadline",
        )
        self.assertEqual(exceptions, [], f"Workers raised exceptions: {exceptions!r}")
        self.assertEqual(len(created_ids), worker_count)
        self.assertEqual(
            sorted(created_ids),
            [f"TICKET-{number:05d}" for number in range(1, worker_count + 1)],
        )


class RoutedSequenceAllocationTest(TransactionTestCase):
    """Verify routed writes and sequence allocation stay on the routed database."""

    databases = {"default", "routed"}

    def test_routed_model_and_sequence_use_routed_database(self):
        self.assertTrue(_database_alias_names_distinct())

        _ensure_routed_tables_exist()
        try:
            with override_settings(DATABASE_ROUTERS=['tests.routers.RoutedSequenceRouter']):
                instance = RoutedSequenceModel.objects.create()

            self.assertEqual(instance.sequence_value, "ROUTED-00001")
            self.assertTrue(
                RoutedSequenceModel.objects.using("routed").filter(pk=instance.pk).exists()
            )
            self.assertFalse(
                RoutedSequenceModel.objects.using("default").filter(pk=instance.pk).exists()
            )

            sequence_key = "tests.routedsequencemodel.sequence_value"
            routed_sequence = Sequence.objects.using("routed").get(key=sequence_key)
            self.assertEqual(routed_sequence.last_value, 1)
            self.assertFalse(Sequence.objects.using("default").filter(key=sequence_key).exists())
        finally:
            _drop_routed_tables()


class FieldConfigurationTest(TestCase):
    """Test various field configuration options."""

    def test_field_is_not_editable(self):
        """Verify field is not editable by default."""
        field = SimpleSequenceModel._meta.get_field('order_id')
        self.assertFalse(field.editable)

    def test_field_is_blank(self):
        """Verify field is blank by default."""
        field = SimpleSequenceModel._meta.get_field('order_id')
        self.assertTrue(field.blank)

    def test_format_string_validation(self):
        """Test that format strings without {seq} are rejected."""
        with self.assertRaises(ValueError) as cm:
            FormattedAutoField(format_string="NO-SEQUENCE")

        self.assertIn("must contain", str(cm.exception))
        self.assertIn("seq", str(cm.exception).lower())


class SequenceModelTest(TestCase):
    """Test the Sequence model functionality."""

    def test_sequence_str_representation(self):
        """Test the __str__ method of Sequence."""
        seq = Sequence.objects.create(
            key="test.model.field",
            last_value=42
        )
        self.assertEqual(str(seq), "test.model.field (last_value=42)")

    def test_sequence_get_next_value(self):
        """Test the get_next_value method."""
        seq = Sequence.objects.create(
            key="test.sequence",
            last_value=10
        )

        with transaction.atomic():
            seq = Sequence.objects.select_for_update().get(key="test.sequence")
            next_val = seq.get_next_value()

        self.assertEqual(next_val, 11)

        # Verify it was saved
        seq.refresh_from_db()
        self.assertEqual(seq.last_value, 11)

    def test_sequence_created_and_updated_at(self):
        """Verify created_at and updated_at fields work."""
        seq = Sequence.objects.create(
            key="test.timestamps",
            last_value=0
        )

        self.assertIsNotNone(seq.created_at)
        self.assertIsNotNone(seq.updated_at)

        original_updated = seq.updated_at

        # Wait a tiny bit and update
        import time
        time.sleep(0.01)

        with transaction.atomic():
            seq = Sequence.objects.select_for_update().get(key="test.timestamps")
            seq.get_next_value()

        seq.refresh_from_db()
        self.assertGreater(seq.updated_at, original_updated)


class PackageMetadataTest(TestCase):
    """Test package metadata and runtime version contract."""

    def test_runtime_version_matches_installed_metadata(self):
        """The installed distribution version must match formatted_autofield.__version__."""
        from formatted_autofield import __version__ as runtime_version

        installed_version = version("django-formatted-autofield")

        self.assertEqual(runtime_version, installed_version)
