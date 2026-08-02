from datetime import datetime
from django.db import models
from formatted_autofield import FormattedAutoField


class SimpleSequenceModel(models.Model):
    """Model with basic sequential IDs (SEQ-001, SEQ-002, etc.)"""

    order_id = FormattedAutoField(
        format_string="SEQ-{seq:03d}",
        primary_key=True
    )
    description = models.CharField(max_length=100, blank=True)

    class Meta:
        app_label = 'tests'


class CustomPlaceholderModel(models.Model):
    """Model with custom placeholder using a callable"""

    item_code = FormattedAutoField(
        format_string="{prefix}-{seq:03d}",
        placeholders={
            "prefix": lambda: "ABC"
        },
        primary_key=True
    )
    name = models.CharField(max_length=100, blank=True)

    class Meta:
        app_label = 'tests'


class YearBasedModel(models.Model):
    """Model with year in the format (matching spec example)"""

    order_number = FormattedAutoField(
        format_string="PO-{year}-{seq:05d}",
        placeholders={
            "year": lambda: datetime.now().year
        },
        primary_key=True
    )
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        app_label = 'tests'


class CustomStartModel(models.Model):
    """Model with custom starting value"""

    invoice_number = FormattedAutoField(
        format_string="INV-{seq}",
        start_at=1000,
        primary_key=True
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        app_label = 'tests'


class ManualOverrideModel(models.Model):
    """Model for testing manual value override"""

    code = FormattedAutoField(
        format_string="CODE-{seq:04d}",
        max_length=50
    )
    name = models.CharField(max_length=100)

    class Meta:
        app_label = 'tests'


class ConcurrencyTestModel(models.Model):
    """Model for testing concurrent access"""

    ticket_number = FormattedAutoField(
        format_string="TICKET-{seq:05d}",
        primary_key=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'tests'


class RoutedSequenceModel(models.Model):
    """Model used only for router-based sequence allocation coverage."""

    sequence_value = FormattedAutoField(
        format_string="ROUTED-{seq:05d}",
        primary_key=True
    )

    class Meta:
        app_label = 'tests'
