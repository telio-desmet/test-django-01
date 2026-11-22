"""Modèles du blog.

Un modèle = une table SQL + une classe Python pour la manipuler via l'ORM.
On définit ici les données, leurs relations et quelques règles métier.
"""

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import Truncator, slugify


class Category(models.Model):
    """Une catégorie (ex. « Django », « Python »). Un article a au plus une catégorie."""

    name = models.CharField('nom', max_length=80, unique=True)
    slug = models.SlugField('slug', max_length=100, unique=True, blank=True)
    description = models.TextField('description', blank=True)

    class Meta:
        ordering = ['name']  # ordre par défaut des QuerySet
        verbose_name = 'catégorie'
        verbose_name_plural = 'catégories'

    def save(self, *args, **kwargs):
        """Génère le slug à partir du nom si l'utilisateur ne l'a pas fourni."""
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('blog:category_posts', args=[self.slug])


class Tag(models.Model):
    """Un mot-clé. Un article peut avoir plusieurs tags, et inversement."""

    name = models.CharField('nom', max_length=50, unique=True)
    slug = models.SlugField('slug', max_length=60, unique=True, blank=True)

    class Meta:
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('blog:tag_posts', args=[self.slug])


class PostManager(models.Manager):
    """Manager personnalisé : des raccourcis de requêtes réutilisables.

    `models.Manager` est la classe qui fournit `.all()`, `.filter()`, etc.
    En ajoutant nos propres méthodes, on évite de répéter les filtres partout.
    """

    def published(self):
        return self.filter(status=self.model.Status.PUBLISHED)

    def drafts(self):
        return self.filter(status=self.model.Status.DRAFT)


class Post(models.Model):
    """Un article de blog, publié ou en brouillon."""

    class Status(models.TextChoices):
        """Choices typées : la valeur stockée en BDD et le libellé affiché."""

        DRAFT = 'draft', 'Brouillon'
        PUBLISHED = 'published', 'Publié'

    title = models.CharField('titre', max_length=200)
    slug = models.SlugField('slug', max_length=220, unique=True, blank=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='posts',
        verbose_name='auteur',
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,  # supprimer une catégorie ne supprime pas les articles
        null=True,
        blank=True,
        related_name='posts',
        verbose_name='catégorie',
    )
    tags = models.ManyToManyField(Tag, blank=True, related_name='posts', verbose_name='tags')
    lead = models.CharField(
        'introduction',
        max_length=300,
        blank=True,
        help_text="Une ou deux phrases affichées dans la liste des articles.",
    )
    body = models.TextField('contenu')
    status = models.CharField(
        'statut',
        max_length=10,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )
    created_at = models.DateTimeField('créé le', auto_now_add=True)
    updated_at = models.DateTimeField('modifié le', auto_now=True)
    published_at = models.DateTimeField('publié le', null=True, blank=True, db_index=True)

    objects = PostManager()

    class Meta:
        ordering = ['-published_at', '-created_at']
        verbose_name = 'article'
        verbose_name_plural = 'articles'
        indexes = [
            # Index composite utile pour le filtre « publiés, du plus récent au plus ancien ».
            models.Index(fields=['status', '-published_at']),
        ]

    def save(self, *args, **kwargs):
        """Règles métier appliquées à chaque enregistrement.

        1. slug unique généré depuis le titre (avec suffixe -2, -3, ... si conflit) ;
        2. published_at rempli automatiquement à la première publication ;
        3. repassé à None si l'article redevient brouillon.
        """
        if not self.slug:
            base = slugify(self.title) or 'article'
            self.slug = base
            suffix = 1
            while (
                Post.objects.filter(slug=self.slug)
                .exclude(pk=self.pk)
                .exists()
            ):
                suffix += 1
                self.slug = f'{base}-{suffix}'

        if self.status == self.Status.PUBLISHED and self.published_at is None:
            self.published_at = timezone.now()
        elif self.status == self.Status.DRAFT:
            self.published_at = None

        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        """URL canonique de l'objet, utilisée par les vues génériques après un formulaire."""
        return reverse('blog:post_detail', args=[self.pk, self.slug])

    @property
    def is_published(self):
        return self.status == self.Status.PUBLISHED

    def excerpt(self, length=160):
        """Extrait lisible pour la liste des articles."""
        return self.lead or Truncator(self.body).chars(length)

    def approved_comments(self):
        """Seuls les commentaires acceptés sont affichés publiquement."""
        return self.comments.filter(approved=True)


class Comment(models.Model):
    """Commentaire d'un visiteur, soumis à modération (approved=False par défaut)."""

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='article',
    )
    author = models.CharField('nom', max_length=80)
    email = models.EmailField('email')
    body = models.TextField('message')
    created_at = models.DateTimeField('envoyé le', auto_now_add=True)
    approved = models.BooleanField('approuvé', default=False)

    class Meta:
        ordering = ['created_at']
        verbose_name = 'commentaire'
        verbose_name_plural = 'commentaires'

    def __str__(self):
        return f'Commentaire de {self.author} sur « {self.post.title} »'
