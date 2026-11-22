"""URLs de l'application blog.

`app_name` crée un namespace : on écrit `{% url 'blog:post_list' %}` au lieu de
`{% url 'post_list' %}`. Cela évite les collisions si une autre application
a aussi une vue appelée `post_list`.
"""

from django.urls import path

from . import views

app_name = 'blog'

urlpatterns = [
    path('', views.PostListView.as_view(), name='post_list'),
    path('about/', views.AboutView.as_view(), name='about'),
    path('category/<slug:category_slug>/', views.CategoryPostListView.as_view(), name='category_posts'),
    path('tag/<slug:tag_slug>/', views.TagPostListView.as_view(), name='tag_posts'),
    path('drafts/', views.DraftListView.as_view(), name='post_draft_list'),
    path('post/new/', views.PostCreateView.as_view(), name='post_create'),
    # Important : ces trois motifs doivent venir AVANT le motif « détail »
    # sinon `post/1/edit/` serait interprété comme un article de slug « edit ».
    path('post/<int:pk>/edit/', views.PostUpdateView.as_view(), name='post_update'),
    path('post/<int:pk>/delete/', views.PostDeleteView.as_view(), name='post_delete'),
    path('post/<int:pk>/comment/', views.CommentCreateView.as_view(), name='comment_create'),
    path('post/<int:pk>/<slug:slug>/', views.PostDetailView.as_view(), name='post_detail'),
]
