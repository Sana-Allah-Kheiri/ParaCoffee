import uuid

from django.db import models

from .engine import initial_state


class Lab(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    revision = models.PositiveBigIntegerField(default=0)
    state = models.JSONField(default=initial_state)
    updated = models.DateTimeField(auto_now=True)
