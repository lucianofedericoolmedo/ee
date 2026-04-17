from django.contrib import admin

from backend.core.models import Item


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ["id", "celery_task_uuid", "user"]
    readonly_fields = ["ai_description", "celery_task_uuid"]
