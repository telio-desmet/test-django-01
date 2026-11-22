"""Vues du blog.

On utilise presque exclusivement des vues génériques basées sur des classes
(Class-Based Views). Chaque vue fait « une chose » et se compose avec des mixins.
"""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)

from .forms import CommentForm, PostForm
from .models import Category, Comment, Post, Tag


class PostListView(ListView):
    """Page d'accueil : liste des articles publiés, avec recherche et pagination."""

    model = Post
    template_name = 'blog/post_list.html'
    context_object_name = 'posts'  # nom de la variable dans le template
    paginate_by = 5

    def get_queryset(self):
        """Construit le QuerySet affiché.

        `select_related` fait une JOIN SQL pour les relations « un » (auteur,
        catégorie) ; `prefetch_related` fait une requête séparée pour les « plusieurs »
        (tags). Les deux évitent le fameux problème N+1 requêtes.
        """
        queryset = (
            Post.objects.published()
            .select_related('author', 'category')
            .prefetch_related('tags')
        )

        # Recherche simple sur plusieurs champs avec des OR (Q objects).
        query = self.request.GET.get('q', '').strip()
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query)
                | Q(lead__icontains=query)
                | Q(body__icontains=query)
                | Q(tags__name__icontains=query)
            ).distinct()  # un article peut correspondre via plusieurs tags

        # Ce filtre est utilisé par la vue « catégorie » via l'URL.
        category_slug = self.kwargs.get('category_slug')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)

        return queryset

    def get_context_data(self, **kwargs):
        """Ajoute des données au contexte transmis au template."""
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')

        # `annotate` compte les articles publiés par catégorie/tag en SQL.
        published = Q(posts__status=Post.Status.PUBLISHED)
        context['categories'] = Category.objects.annotate(
            post_count=Count('posts', filter=published)
        )
        context['tags'] = Tag.objects.annotate(post_count=Count('posts', filter=published))
        return context


class CategoryPostListView(PostListView):
    """Même liste, mais restreinte à une catégorie."""

    def get_queryset(self):
        return super().get_queryset().filter(category__slug=self.kwargs['category_slug'])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['active_category'] = get_object_or_404(
            Category, slug=self.kwargs['category_slug']
        )
        return context


class TagPostListView(PostListView):
    """Même liste, mais restreinte à un tag."""

    def get_queryset(self):
        return super().get_queryset().filter(tags__slug=self.kwargs['tag_slug'])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['active_tag'] = get_object_or_404(Tag, slug=self.kwargs['tag_slug'])
        return context


class PostDetailView(DetailView):
    """Affiche un article + ses commentaires approuvés + le formulaire de commentaire."""

    model = Post
    template_name = 'blog/post_detail.html'
    context_object_name = 'post'

    def get_queryset(self):
        queryset = (
            super()
            .get_queryset()
            .select_related('author', 'category')
            .prefetch_related('tags')
        )
        # Un visiteur ne voit que les articles publiés.
        # L'auteur peut en plus voir ses propres brouillons.
        if self.request.user.is_authenticated:
            return queryset.filter(
                Q(status=Post.Status.PUBLISHED) | Q(author=self.request.user)
            )
        return queryset.filter(status=Post.Status.PUBLISHED)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comments'] = self.object.approved_comments()
        context['comment_form'] = CommentForm()
        return context


class CommentCreateView(CreateView):
    """Ajoute un commentaire, puis ramène à l'article."""

    model = Comment
    form_class = CommentForm
    template_name = 'blog/comment_form.html'

    def dispatch(self, request, *args, **kwargs):
        """Vérifie que l'article existe et est publié avant tout traitement.

        `dispatch` est la première méthode appelée par une vue CBV : elle reçoit
        la requête, choisit get()/post(), puis renvoie la réponse.
        """
        # Attention à ne pas appeler cet attribut `self.post` : cela écraserait
        # la méthode `post()` de la vue et provoquerait une TypeError.
        self.article = get_object_or_404(
            Post, pk=kwargs['pk'], status=Post.Status.PUBLISHED
        )
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        """Le formulaire est valide : on relie le commentaire à l'article."""
        form.instance.post = self.article
        messages.success(
            self.request,
            'Merci ! Votre commentaire est en attente de modération.',
        )
        return super().form_valid(form)

    def get_success_url(self):
        return self.article.get_absolute_url()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['post'] = self.article
        return context


class PostAuthorRequiredMixin(UserPassesTestMixin):
    """Refuse l'accès si l'utilisateur n'est pas l'auteur (ou superuser)."""

    def test_func(self):
        post = self.get_object()
        return post.author == self.request.user or self.request.user.is_superuser


class PostCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """Créer un article : réservé aux utilisateurs connectés."""

    model = Post
    form_class = PostForm
    template_name = 'blog/post_form.html'
    success_message = 'Article créé avec succès.'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class PostUpdateView(LoginRequiredMixin, PostAuthorRequiredMixin, SuccessMessageMixin, UpdateView):
    """Modifier un article : connecté ET auteur (ou admin)."""

    model = Post
    form_class = PostForm
    template_name = 'blog/post_form.html'
    success_message = 'Article mis à jour.'


class PostDeleteView(LoginRequiredMixin, PostAuthorRequiredMixin, DeleteView):
    """Supprimer un article : connecté ET auteur (ou admin)."""

    model = Post
    template_name = 'blog/post_confirm_delete.html'
    success_url = reverse_lazy('blog:post_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Article supprimé.')
        return super().delete(request, *args, **kwargs)


class DraftListView(LoginRequiredMixin, ListView):
    """Brouillons de l'utilisateur connecté uniquement."""

    model = Post
    template_name = 'blog/draft_list.html'
    context_object_name = 'posts'

    def get_queryset(self):
        return Post.objects.drafts().filter(author=self.request.user).select_related('category')


class AboutView(TemplateView):
    """Page statique : aucune logique, juste un template."""

    template_name = 'blog/about.html'
