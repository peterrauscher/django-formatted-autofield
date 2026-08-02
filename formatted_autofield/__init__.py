from ._version import __version__
from .fields import FormattedAutoField

__all__ = ['FormattedAutoField']

# Set default app config
default_app_config = 'formatted_autofield.apps.FormattedAutoFieldConfig'
