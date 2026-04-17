import logging

from django.conf import settings

from backend.core.services.ollama import OllamaApi
from backend.utils.images import image_validations
from config import celery_app

from .base_task import BaseItemTask


@celery_app.task(base=BaseItemTask)
def get_image_description(instance_id):
    from backend.core.models import Item

    item = Item.objects.get(id=instance_id)
    image_validations(item.image)

    ollama_vision = OllamaApi(model=settings.MODEL_NAME)
    prompt = f"Please give me a detail description of the item in this image. Here's additional information: {item.user_help_input}"
    response = ollama_vision.generate(prompt, image=item.image.read())

    logging.info(f"Successfully processed image for item {instance_id}")
    return response.response
