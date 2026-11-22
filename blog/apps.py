from django.apps import AppConfig


class BlogConfig(AppConfig):
    name = 'blog'
    # Format des clés primaires créées par les futures migrations.
    default_auto_field = 'django.db.models.BigAutoField'
    verbose_name = 'Blog'
