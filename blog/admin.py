"""Personnalisation de l'interface d'administration.

Le but est d'avoir un back-office utilisable pour créer du contenu et pour
comprendre ce que Django génère automatiquement (formulaires, liste, filtres...).
"""

from django.contrib import admin
from django.utils import timezone

from .models import Category, Comment, Post, Tag


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'post_count')
    search_fields = ('name',)
    # Remplit automatiquement `slug` à partir de `name` côté navigateur.
    prepopulated_fields = {'slug': ('name',)}

    @admin.display(description='Articles')
    def post_count(self, obj):
        return obj.posts.count()


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'post_count')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

    @admin.display(description='Articles')
    def post_count(self, obj):
        return obj.posts.count()


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'status', 'published_at')
    list_filter = ('status', 'category', 'tags', 'created_at')
    search_fields = ('title', 'lead', 'body', 'author__username')
    prepopulated_fields = {'slug': ('title',)}
    # Interface « deux colonnes » pratique pour les relations ManyToMany.
    filter_horizontal = ('tags',)
    # Navigation par date au-dessus de la liste.
    date_hierarchy = 'published_at'
    actions = ('mark_published', 'mark_draft')

    @admin.action(description='Publier les articles sélectionnés')
    def mark_published(self, request, queryset):
        # Attention : QuerySet.update() ne passe PAS par Post.save().
        # On doit donc renseigner published_at nous-mêmes.
        count = queryset.update(
            status=Post.Status.PUBLISHED,
            published_at=timezone.now(),
        )
        self.message_user(request, f'{count} article(s) publié(s).')

    @admin.action(description='Repasser en brouillon')
    def mark_draft(self, request, queryset):
        count = queryset.update(status=Post.Status.DRAFT, published_at=None)
        self.message_user(request, f'{count} article(s) repassé(s) en brouillon.')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('author', 'post', 'approved', 'created_at')
    list_filter = ('approved', 'created_at')
    search_fields = ('author', 'email', 'body', 'post__title')
    actions = ('approve_comments',)

    @admin.action(description='Approuver les commentaires sélectionnés')
    def approve_comments(self, request, queryset):
        count = queryset.update(approved=True)
        self.message_user(request, f'{count} commentaire(s) approuvé(s).')
