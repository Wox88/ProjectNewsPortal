from django.contrib import admin
from .models import Appointment

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'category', 'name_of_post', 'preview_text')
    list_filter = ('category', 'user')
    search_fields = ('name_of_post', 'text_of_post')
    raw_id_fields = ('user',)

    def preview_text(self, obj):
        return obj.text_of_post[:50] + '...' if len(obj.text_of_post) > 50 else obj.text_of_post
    preview_text.short_description = 'Превью текста'