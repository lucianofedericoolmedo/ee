import logging

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.images import get_image_dimensions
from django.db import models, transaction
from django.db.models.signals import post_save
from django.dispatch import receiver
from django_extensions.db.models import TimeStampedModel

from backend.core.tasks import get_image_description

# from backend.utils.images import image_validations

User = get_user_model()


def validate_image(image):
    try:
        width, height = get_image_dimensions(image)
        if width is None or height is None:
            raise ValidationError("Invalid image file.")
    except Exception:
        raise ValidationError("Invalid image file.")


class Item(TimeStampedModel):
    image = models.ImageField(upload_to="images/", validators=[validate_image])
    user_help_input = models.TextField()
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=False, null=False)
    ai_description = models.TextField()
    celery_task_uuid = models.UUIDField(null=True, editable=False)


@receiver(post_save, sender=Item, dispatch_uid="get_image_description")
def get_image_description_on_save(instance: Item = None, created=None, **kwargs):
    if created:
        logging.info(f"Dispatching {instance.id}.")
        # TODO: Send only image to celery?
        transaction.on_commit(lambda: get_image_description.delay(instance.id))
