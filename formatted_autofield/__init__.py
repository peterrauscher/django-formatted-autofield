"""
Django Formatted AutoField

A Django field that automatically generates formatted IDs with concurrency-safe sequence management.
"""

from .fields import FormattedAutoField

__version__ = '0.1.0'
__all__ = ['FormattedAutoField']

# Set default app config
default_app_config = 'formatted_autofield.apps.FormattedAutoFieldConfig'
