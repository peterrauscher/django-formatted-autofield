from formatted_autofield.models import Sequence
from .models import RoutedSequenceModel


class RoutedSequenceRouter:
    """Route the routed test model and its sequence writes to the routed DB."""

    def db_for_write(self, model, **hints):
        instance = hints.get("instance")

        if model is RoutedSequenceModel:
            return "routed"

        if model is Sequence and isinstance(instance, RoutedSequenceModel):
            return "routed"

        return None
