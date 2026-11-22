# Mon blog Django — projet de démonstration

Un petit blog complet, écrit pour **apprendre Django en lisant du code réel**.
Il ne s'agit pas d'un squelette minimal : on y trouve les briques qu'on utilise
vraiment dans un projet — modèles et relations, ORM, migrations, admin, vues
générées par classes, formulaires, authentification, permissions, tests et fichiers
statiques.

> Version utilisée : **Django 6.1.3** / **Python 3.15**. Le code reste compatible
> avec les versions 5.x récentes, à quelques détails de configuration près.

---

## Sommaire

1. [Démarrage express](#1-démarrage-express)
2. [Parcours guidé : 10 étapes pour lire le projet](#2-parcours-guidé-10-étapes-pour-lire-le-projet)
3. [Arborescence des fichiers](#3-arborescence-des-fichiers)
4. [Le cycle d'une requête](#4-le-cycle-dune-requête)
5. [La configuration (`config/settings.py`)](#5-la-configuration-configsettingspy)
6. [Les URLs](#6-les-urls)
7. [Les modèles et l'ORM](#7-les-modèles-et-lorm)
8. [L'interface d'administration](#8-linterface-dadministration)
9. [Les vues](#9-les-vues)
10. [Les templates et les fichiers statiques](#10-les-templates-et-les-fichiers-statiques)
11. [Les formulaires](#11-les-formulaires)
12. [Authentification et permissions](#12-authentification-et-permissions)
13. [Le système de commentaires](#13-le-système-de-commentaires)
14. [Les tests](#14-les-tests)
15. [Pochettes de commandes](#15-pochettes-de-commandes)
16. [Exercices dans le shell Django](#16-exercices-dans-le-shell-django)
17. [Pistes pour aller plus loin](#17-pistes-pour-aller-plus-loin)
18. [Dépannage](#18-dépannage)
19. [Glossaire](#19-glossaire)

---

## 1. Démarrage express

### avec un environnement virtuel

```powershell
# PowerShell / Windows
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

```bash
# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Ouvrez ensuite <http://127.0.0.1:8000/>.

> Sur Windows, si la commande `django-admin` n'est pas reconnue, utilisez toujours
> `python -m django ...` (par exemple `python -m django startproject config .`).
> `python manage.py ...` fonctionne, lui, sans manipulation du PATH.

### Comptes de démonstration

La commande `seed_demo` crée des données et deux comptes :

| Utilisateur | Mot de passe | Rôle |
|---|---|---|
| `alice` | `demo12345` | superuser : admin + tous les droits sur les articles |
| `bob` | `demo12345` | utilisateur normal : peut écrire ses propres articles |

Elle crée aussi :

- 2 catégories (`Django`, `Python`) et 3 tags ;
- 3 articles publiés + 1 brouillon (invisible sans connexion) ;
- 1 commentaire approuvé et 1 commentaire en attente de modération.

La commande est **idempotente** : vous pouvez la relancer sans créer de doublons.

### Les pages à visiter

| URL | Description |
|---|---|
| `/` | liste des articles publiés, recherche, filtres, pagination |
| `/category/django/` | articles d'une catégorie |
| `/tag/orm/` | articles d'un tag |
| `/post/1/bienvenue-sur-ce-blog/` | détail d'un article + commentaires |
| `/drafts/` | brouillons de l'utilisateur connecté (`alice`) |
| `/post/new/` | création d'article (connecté) |
| `/accounts/login/` | connexion |
| `/admin/` | administration (compte `alice`) |
| `/about/` | page statique expliquant le projet |

---

## 2. Parcours guidé : 10 étapes pour lire le projet

Si vous voulez comprendre **comment ça marche** et pas seulement le faire tourner,
suivez cet ordre :

1. `config/urls.py` — voyez comment les URLs sont réparties entre projets et apps.
2. `blog/urls.py` — repérez les `name=` : ce sont eux que les templates utilisent.
3. `blog/models.py` — lisez `Category`, `Tag`, `Post`, `Comment` dans cet ordre.
4. `blog/migrations/0001_initial.py` — constatez ce que Django a généré depuis vos modèles.
5. `blog/views.py` — commencez par `PostListView`, puis `PostDetailView`.
6. `blog/templates/base.html` et `blog/templates/blog/post_list.html` — l'héritage de templates.
7. `blog/forms.py` — `PostForm` et `CommentForm`, avec leurs méthodes `clean_*`.
8. `blog/views.py` (suite) — `PostCreateView`, le mixin `PostAuthorRequiredMixin`.
9. `blog/admin.py` — personnalisation du back-office et actions de masse.
10. `blog/tests/` — 30 tests qui verrouillent le comportement de tout ce qui précède.

---

## 3. Arborescence des fichiers

```text
test-django-01/
├── manage.py                         # point d'entrée de toutes les commandes
├── requirements.txt                  # dépendance : Django 6.1.3
├── .gitignore                        # exclut db.sqlite3, __pycache__, ...
├── config/                           # le PROJET (configuration globale)
│   ├── settings.py                   #   réglages (BDD, apps, templates, auth...)
│   ├── urls.py                       #   URLs racines : admin, auth, blog
│   ├── asgi.py / wsgi.py             #   points d'entrée pour un serveur de prod
│   └── __init__.py
├── blog/                             # l'APPLICATION (fonctionnalités métier)
│   ├── models.py                     #   structures de données + règles métier
│   ├── views.py                      #   logique de réponse HTTP
│   ├── urls.py                       #   URLs propres au blog (+ namespace)
│   ├── forms.py                      #   formulaires et validation
│   ├── admin.py                      #   personnalisation de /admin/
│   ├── apps.py                       #   configuration de l'app
│   ├── management/commands/
│   │   └── seed_demo.py              #   commande `python manage.py seed_demo`
│   ├── migrations/
│   │   └── 0001_initial.py           #   schéma de base généré automatiquement
│   ├── tests/
│   │   ├── test_models.py
│   │   ├── test_forms.py
│   │   └── test_views.py
│   └── templates/blog/               #   templates « locaux » de l'app
│       ├── post_list.html
│       ├── post_detail.html
│       ├── post_form.html
│       ├── post_confirm_delete.html
│       ├── draft_list.html
│       ├── comment_form.html
│       ├── about.html
│       └── _pagination.html          #   partiel réutilisé (préfixe _)
├── templates/                        # templates GLOBAUX au projet
│   ├── base.html                     #   squelette commun à toutes les pages
│   └── registration/login.html       #   template attendu par django.contrib.auth
├── static/blog/style.css             # feuille de style du blog
└── db.sqlite3                        # base de données locale (non versionnée)
```

**Projet vs application** : le *projet* (`config/`) contient la configuration et
les URLs globales ; une *application* (`blog/`) est un module réutilisable qui
regroupe des modèles, des vues et des templates. Un projet peut contenir
plusieurs applications.

Django trouve les templates dans deux endroits :

- `TEMPLATES['DIRS'] = [BASE_DIR / 'templates']` pour les templates globaux ;
- `APP_DIRS = True` pour les dossiers `templates/` internes à chaque app.

Comme `blog/templates/blog/post_list.html` est dans un dossier `blog/`, on écrit
`{% extends 'blog/post_list.html' %}` : ce sous-dossier évite les collisions
entre applications.

---

## 4. Le cycle d'une requête

Prenons l'URL `/post/1/bienvenue-sur-ce-blog/` :

```text
Navigateur
   │  GET /post/1/bienvenue-sur-ce-blog/
   ▼
middlewares (security, sessions, auth, messages, CSRF...)
   │
   ▼
config/urls.py  ──►  path('', include('blog.urls'))
   │
   ▼
blog/urls.py    ──►  path('post/<int:pk>/<slug:slug>/', PostDetailView)
   │                  les convertisseurs <int:pk> et <slug:slug> extraient
   │                  pk=1 et slug='bienvenue-sur-ce-blog'
   ▼
PostDetailView.get_queryset()
   │  SELECT ... FROM blog_post WHERE id = 1 AND status = 'published'
   │  (+ jointures auteur/catégorie via select_related)
   ▼
PostDetailView.get_context_data()
   │  ajoute `post`, `comments`, `comment_form` au contexte
   ▼
blog/post_detail.html  ──►  hérite de base.html  ──►  HTML
   │
   ▼
middlewares de réponse ──► HttpResponse
```

Les **middlewares** sont des couches traversées par chaque requête et chaque
réponse. Leur ordre dans `MIDDLEWARE` compte : par exemple,
`AuthenticationMiddleware` doit venir avant les vues qui utilisent
`request.user`.

---

## 5. La configuration (`config/settings.py`)

Les réglages importants pour ce projet :

| Réglage | Valeur | Pourquoi |
|---|---|---|
| `SECRET_KEY` | variable d'env `DJANGO_SECRET_KEY`, sinon clé de dev | sert à signer les sessions, jetons CSRF… En production, **jamais** la valeur par défaut. |
| `DEBUG` | `True` par défaut (`DJANGO_DEBUG=1`) | affiche les pages d'erreur détaillées. À désactiver en production. |
| `ALLOWED_HOSTS` | `localhost 127.0.0.1 [::1]` | liste des noms d'hôte acceptés. Ajoutez `testserver` seulement si vous faites des tests hors du lanceur de tests. |
| `INSTALLED_APPS` | apps Django + `'blog'` | Django ne connaît une app que si elle est listée ici ( templates, modèles, commandes de management...). |
| `TEMPLATES[0]['DIRS']` | `BASE_DIR / 'templates'` | dossier global de templates. |
| `LANGUAGE_CODE` / `TIME_ZONE` | `fr-fr` / `Europe/Paris` | influence les formats de dates et les traductions de l'admin. |
| `DATABASES` | SQLite, `db.sqlite3` | parfait pour apprendre : zéro configuration. |
| `STATIC_URL` | `static/` | préfixe public des fichiers CSS/JS/images. |
| `STATICFILES_DIRS` | `BASE_DIR / 'static'` | où Django *cherche* les fichiers statiques sources en dev. |
| `STATIC_ROOT` | `BASE_DIR / 'staticfiles'` | où `collectstatic` *copie* tout en production. Ne pas confondre avec le précédent. |
| `LOGIN_URL` | `'login'` | où rediriger un visiteur non connecté (utilisé par `LoginRequiredMixin`). |
| `LOGIN_REDIRECT_URL` | `'blog:post_list'` | où aller après une connexion réussie. |
| `LOGOUT_REDIRECT_URL` | `'blog:post_list'` | où aller après déconnexion. |

`BASE_DIR` est calculé avec `Path(__file__).resolve().parent.parent` : c'est le
dossier racine du dépôt. Tous les chemins sont construits à partir de lui, ce qui
évite les chemins absolus codés en dur.

Django 6 introduit le réglage `MAILERS` (remplace l'usage direct de
`EMAIL_BACKEND`) ; le projet garde le backend console par défaut. Aucun email
n'est envoyé pour l'instant.

---

## 6. Les URLs

### `config/urls.py`

```python
urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('django.contrib.auth.urls')),
    path('', include('blog.urls')),
]
```

`include('django.contrib.auth.urls')` apporte gratuitement `login`, `logout`,
`password_change`, `password_reset`, etc. Leurs noms (`login`, `logout`...) sont
utilisés dans `LOGIN_URL` et dans les templates.

`include('blog.urls')` délègue le reste au blog. L'ordre des `path()` est
important : Django s'arrête au **premier** motif qui correspond.

### `blog/urls.py` — la table complète

| Chemin | Nom | Vue |
|---|---|---|
| `/` | `blog:post_list` | `PostListView` |
| `/about/` | `blog:about` | `AboutView` |
| `/category/<slug:category_slug>/` | `blog:category_posts` | `CategoryPostListView` |
| `/tag/<slug:tag_slug>/` | `blog:tag_posts` | `TagPostListView` |
| `/drafts/` | `blog:post_draft_list` | `DraftListView` |
| `/post/new/` | `blog:post_create` | `PostCreateView` |
| `/post/<int:pk>/edit/` | `blog:post_update` | `PostUpdateView` |
| `/post/<int:pk>/delete/` | `blog:post_delete` | `PostDeleteView` |
| `/post/<int:pk>/comment/` | `blog:comment_create` | `CommentCreateView` |
| `/post/<int:pk>/<slug:slug>/` | `blog:post_detail` | `PostDetailView` |

Deux notions clés :

- **Les convertisseurs** : `<int:pk>` n'accepte que des entiers, `<slug:slug>`
  que des caractères de slug (`a-z`, `0-9`, `-`, `_`). Si aucun motif ne
  correspond, Django renvoie un 404 automatiquement.
- **`app_name = 'blog'`** crée un namespace. On écrit `{% url 'blog:post_list' %}`
  et `reverse('blog:post_detail', args=[...])`. Sans namespace, deux apps avec
  une vue `post_list` entreraient en conflit.
- **Piège rencontré dans ce projet** : le motif détail `post/<int:pk>/<slug:slug>/`
  correspondait aussi à `post/1/edit/` (slug = `"edit"`) et interceptait les URLs
  d'édition, de suppression et de commentaire. C'est pourquoi ces trois motifs
  sont placés **avant** le motif détail. Les tests couvrent ce cas.

---

## 7. Les modèles et l'ORM

Tout est dans `blog/models.py`.

### Les champs

```python
title = models.CharField('titre', max_length=200)
body = models.TextField('contenu')
status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
published_at = models.DateTimeField(null=True, blank=True, db_index=True)
```

- `CharField` = `VARCHAR`, `TextField` = texte long, `DateTimeField` = date+heure.
- `null=True` agit sur la **base** (colonne `NULL`) ; `blank=True` agit sur les
  **formulaires** (champ facultatif). On met souvent les deux ensemble.
- `db_index=True` crée un index SQL : les filtres et tris sur ce champ sont plus
  rapides. `Meta.indexes` permet même un index composite `(status, -published_at)`.
- `choices` avec `models.TextChoices` donne des constantes typées
  (`Post.Status.PUBLISHED`) **et** des libellés traduits pour l'admin.
- `auto_now_add=True` remplit la date à la création ; `auto_now=True` la met à
  jour à chaque `save()`.

### Les relations

```text
User  ──1──►  Post  ◄──1── Category         (ForeignKey)
                 │
                 └───────*── Tag             (ManyToManyField)
                 │
                 └──1──►  Comment            (ForeignKey, related_name='comments')
```

- `ForeignKey` : beaucoup d'articles peuvent appartenir à un auteur. Par défaut,
  `on_delete=models.CASCADE` supprime les articles si l'utilisateur est supprimé.
  Pour la catégorie, on utilise `SET_NULL` : supprimer une catégorie ne doit pas
  effacer les articles.
- `related_name='posts'` permet d'écrire `user.posts.all()` au lieu de
  `user.post_set.all()`. Côté commentaires, `related_name='comments'` donne
  `post.comments.all()`.
- `ManyToManyField` génère une **table de jointure** (invisible dans le code) ;
  c'est pour ça qu'on peut faire `post.tags.set([...])` ou
  `tag.posts.all()` dans les deux sens.

### Le manager personnalisé

```python
class PostManager(models.Manager):
    def published(self):
        return self.filter(status=self.model.Status.PUBLISHED)

    def drafts(self):
        return self.filter(status=self.model.Status.DRAFT)

class Post(models.Model):
    objects = PostManager()
```

`objects` est le manager par défaut : c'est la porte d'entrée de toutes les
requêtes (`Post.objects.all()`, `.filter()`, `.get()`...). En ajoutant
`published()` et `drafts()`, on centralise une règle qui sinon serait copiée
dans chaque vue. `self.model` désigne la classe associée au manager, ici `Post`.

### La surcharge de `save()`

`Post.save()` applique trois règles métier à chaque enregistrement :

1. **Slug automatique et unique** : `slugify(self.title)`, puis `-2`, `-3`, ...
   si le slug existe déjà. Le test `test_slug_is_unique_even_with_same_title`
   vérifie ce comportement.
2. **Date de publication** : passer en `PUBLISHED` remplit `published_at` une
   fois ; repasser en `DRAFT` remet `published_at` à `None`.
3. `super().save(*args, **kwargs)` fait le vrai `INSERT`/`UPDATE` en SQL.

⚠️ **Important** : `QuerySet.update()` ne passe **pas** par `save()`. C'est pour
cela que les actions de l'admin `mark_published` / `mark_draft` renseignent
`published_at` explicitement. C'est une différence classique et source de bugs.

### `Meta`

- `ordering = ['-published_at', '-created_at']` : ordre par défaut des listes
  (le `-` signifie décroissant).
- `verbose_name` / `verbose_name_plural` : libellés français dans l'admin.
- `indexes` : index composite pour la requête la plus fréquente.

### Les migrations

Une **migration** est un fichier Python qui décrit comment faire évoluer la base
(créer une table, ajouter une colonne...).

```powershell
python manage.py makemigrations blog   # compare modèles ↔ migrations, génère le fichier
python manage.py migrate               # applique les migrations à db.sqlite3
python manage.py showmigrations        # voit lesquelles sont appliquées
```

`blog/migrations/0001_initial.py` a été généré automatiquement : ne l'écrivez pas
à la main. Si vous changez un champ plus tard, relancez `makemigrations`. La
table `django_migrations` mémorise ce qui a déjà été appliqué.

### Requêtes utiles vues dans le projet

```python
# OU logique avec les objets Q
Post.objects.filter(Q(title__icontains='django') | Q(body__icontains='django'))

# jointures pour éviter le problème N+1
Post.objects.select_related('author', 'category').prefetch_related('tags')

# compter par groupe (en SQL, pas en Python)
Category.objects.annotate(post_count=Count('posts', filter=Q(posts__status='published')))
```

---

## 8. L'interface d'administration

`blog/admin.py` enregistre les quatre modèles avec `@admin.register(...)`.

Fonctionnalités montrées :

- `list_display` : colonnes de la liste ;
- `list_filter` : filtres latéraux (statut, catégorie, tags, date) ;
- `search_fields` : recherche, y compris sur une relation avec `author__username` ;
- `prepopulated_fields` : le slug se remplit depuis le titre dans le formulaire ;
- `filter_horizontal` : widget à deux colonnes pour les tags ;
- `date_hierarchy` : navigation par année/mois au-dessus de la liste ;
- `@admin.display(description=...)` : libellé personnalisé d'une colonne calculée ;
- `actions` : « Publier », « Repasser en brouillon », « Approuver les commentaires ».

L'admin génère aussi automatiquement les formulaires de création/édition et la
gestion des utilisateurs. C'est le moyen le plus rapide de peupler une base au
début d'un projet.

---

## 9. Les vues

Presque toutes les vues sont des **Class-Based Views** (CBV) de
`django.views.generic`.

| Vue | Rôle | Concepts démontrés |
|---|---|---|
| `PostListView` | liste, recherche, pagination | `get_queryset()`, `get_context_data()`, `Q`, `annotate()`, `select_related()` |
| `CategoryPostListView` | liste filtrée | héritage d'une CBV, `self.kwargs` |
| `TagPostListView` | liste filtrée | idem avec une relation ManyToMany |
| `PostDetailView` | détail d'article | visibilité conditionnelle selon `request.user` |
| `CommentCreateView` | ajout d'un commentaire | `dispatch()`, `form_valid()`, `get_success_url()` |
| `PostCreateView` | création | `LoginRequiredMixin`, `SuccessMessageMixin`, auteur forcé |
| `PostUpdateView` | édition | `UserPassesTestMixin` personnalisé |
| `PostDeleteView` | suppression | `DeleteView`, `success_url` avec `reverse_lazy` |
| `DraftListView` | brouillons de l'utilisateur | filtre sur `request.user` |
| `AboutView` | page statique | `TemplateView` |

### Les méthodes que l'on surcharge

Une CBV reçoit la requête dans `dispatch()`, qui appelle ensuite `get()` ou
`post()`. Les méthodes les plus utiles à personnaliser :

- **`get_queryset()`** — quels objets sont accessibles ? C'est aussi un filtre de
  sécurité : `PostDetailView` exclut les brouillons des visiteurs anonymes et des
  autres utilisateurs.
- **`get_context_data()`** — quelles variables ajouter au template ? On appelle
  toujours `super().get_context_data(**kwargs)` pour garder `object`,
  `page_obj`, `paginator`, etc.
- **`form_valid()`** — quoi faire avant d'enregistrer un formulaire valide ?
  Ici : fixer `form.instance.author` ou `form.instance.post`.
- **`get_success_url()`** — où rediriger après succès ? On utilise
  `get_absolute_url()` du modèle, défini dans `models.py`.
- **`dispatch()`** — vérifications avant même le choix de `get()`/`post()`,
  utilisées ici pour vérifier que l'article existe et est publié.

> Piège vécu pendant le développement de ce projet : dans `CommentCreateView`,
> stocker l'article dans `self.post` écrase la méthode `post()` de la vue et
> provoque `TypeError: 'Post' object is not callable`. L'attribut s'appelle donc
> `self.article`. À retenir : une CBV a déjà des méthodes `get`, `post`, `put`...

### Les mixins de permission

```python
class PostUpdateView(
    LoginRequiredMixin,          # 1. doit être connecté
    PostAuthorRequiredMixin,     # 2. doit être l'auteur (ou superuser)
    SuccessMessageMixin,         # 3. ajoute un message de succès
    UpdateView,                  # 4. la vue générique
):
```

L'**ordre d'héritage** (MRO) compte : les mixins à gauche sont examinés en
premier. `LoginRequiredMixin` avant `PostAuthorRequiredMixin` garantit qu'un
visiteur anonyme est redirigé vers la connexion au lieu de recevoir un 403.

`PostAuthorRequiredMixin.test_func()` récupère l'objet avec `self.get_object()`
et compare `post.author` à `request.user`. Si le test échoue,
`UserPassesTestMixin` lève `PermissionDenied` → réponse HTTP 403.

`SuccessMessageMixin` s'appuie sur le framework des messages, affiché dans
`base.html` (`{% if messages %}`) et alimenté par `django.contrib.messages`.

### Recherche et pagination

`PostListView.get_queryset()` combine :

- `Q(title__icontains=q) | Q(lead__icontains=q) | ...` pour un OR ;
- `.distinct()` car un article peut correspondre via plusieurs tags ;
- `self.request.GET.get('q', '')` pour lire la query string ;
- `paginate_by = 5` : la vue ajoute alors `page_obj` et `is_paginated` au
  contexte. Le partiel `_pagination.html` conserve le paramètre `q` dans les
  liens « Suivant / Précédent ».

---

## 10. Les templates et les fichiers statiques

### Héritage

`base.html` définit la structure commune avec trois blocs :

```django
{% block title %}...{% endblock %}
{% if messages %}...{% endif %}
{% block content %}{% endblock %}
```

Chaque page fait `{% extends 'base.html' %}` puis ne remplit que les blocs qui
la concernent. Le header contient la navigation conditionnelle :
`{% if user.is_authenticated %}` affiche « Écrire », « Brouillons » et un
formulaire de déconnexion, sinon un lien « Connexion ».

> Depuis Django 5.0, la **déconnexion se fait en POST** (avec `{% csrf_token %}`),
> pas via un simple lien GET. C'est ce que fait `base.html`.

### Balises utilisées

- `{% url 'blog:post_detail' post.pk post.slug %}` : génère une URL à partir de
  son nom (et inversement, `reverse()` fait la même chose côté Python).
- `{{ post.get_absolute_url }}` : Django appelle automatiquement la méthode sans
  parenthèses dans un template.
- `{{ post.body|linebreaks }}` : filtre qui transforme les retours à la ligne en
  `<p>` / `<br>`.
- `{{ post.published_at|date:'d F Y' }}` : formatage de date localisé en français.
- `{{ query|urlencode }}` : encode la recherche dans les liens de pagination.
- `{% include 'blog/_pagination.html' %}` : insère un partiel réutilisable.

### Fichiers statiques

`{% load static %}` puis `{% static 'blog/style.css' %}` en haut de `base.html`.
 En développement, `django.contrib.staticfiles` sait où trouver le fichier grâce
à `STATICFILES_DIRS`. En production, on lance :

```powershell
python manage.py collectstatic
```

qui copie tous les fichiers statiques (les vôtres **et** ceux de l'admin) dans
`STATIC_ROOT`, d'où un serveur web comme Nginx peut les servir.

---

## 11. Les formulaires

`blog/forms.py` contient deux `ModelForm` : un formulaire dont les champs sont
déduits d'un modèle.

```python
class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'category', 'tags', 'lead', 'body', 'status']
```

- `fields` liste **explicitement** les champs exposés. `author`, `slug` et les
  dates sont volontairement exclus : ils sont gérés par la vue et le modèle.
  C'est une règle de sécurité importante (sinon un utilisateur pourrait choisir
  l'auteur de son article).
- `widgets` personnalise le rendu HTML (`rows` d'un `textarea`, `placeholder`...).
- `help_texts` / `labels` améliorent l'interface.

### Validation

Trois niveaux de validation coexistent :

1. **Validation du modèle** : `max_length`, `EmailField`, `null=False`... Django
   appelle `full_clean()` sur le modèle dans un `ModelForm`.
2. **`clean_<champ>()`** : validation d'un champ précis. `CommentForm.clean_body()`
   refuse un message de moins de 10 caractères.
3. **`clean()`** : validation globale. `PostForm.clean()` exige une introduction
   quand le statut est `Publié`. On utilise `self.add_error('lead', ...)` pour
   attacher l'erreur au bon champ.

Côté template, `{{ form.as_p }}` affiche les champs, leurs erreurs et leurs
aides. Le framework CSRF exige la balise `{% csrf_token %}` dans **tout**
formulaire POST — sans elle, Django renvoie un 403.

`form.save(commit=False)` permet de récupérer une instance non encore enregistrée
(pour lui attribuer `author`, puis appeler `save()` soi-même).

---

## 12. Authentification et permissions

`django.contrib.auth` fournit le modèle `User`, les formulaires de connexion et
les URLs dans `django.contrib.auth.urls`. Le template de connexion attendu se
trouve dans `templates/registration/login.html` : c'est une convention de
Django, pas un choix arbitraire.

Les règles du blog :

| Action | Qui ? | Comment c'est imposé |
|---|---|---|
| Lire un article publié | tout le monde | `PostDetailView.get_queryset()` |
| Voir un brouillon | son auteur (ou superuser) | `get_queryset()` avec `Q(author=request.user)` |
| Créer un article | utilisateur connecté | `LoginRequiredMixin` + `form.instance.author = request.user` |
| Modifier / supprimer | auteur ou superuser | `PostAuthorRequiredMixin` (test → 403) |
| Voir ses brouillons | utilisateur connecté | `get_queryset()` filtré sur `request.user` |
| Commenter | tout le monde | pas de restriction, mais modération |
| Modérer / admin | `is_staff` | `/admin/` + actions |

`request.user` est injecté par `AuthenticationMiddleware`. Pour un visiteur
anonyme, c'est un objet `AnonymousUser` : `is_authenticated` vaut `False` (et
`if user.is_authenticated` dans un template fonctionne pareil).

---

## 13. Le système de commentaires

1. Le formulaire est affiché directement sous l'article via
   `comment_form` ajouté au contexte par `PostDetailView`.
2. `POST /post/<pk>/comment/` arrive dans `CommentCreateView`.
3. `dispatch()` vérifie que l'article existe **et** est publié (404 sinon).
4. `form_valid()` relie le commentaire à l'article, affiche un message
   « en attente de modération », puis redirige vers l'article.
5. `Comment.approved` vaut `False` par défaut : le commentaire est enregistré
   mais invisible publiquement.
6. `Post.approved_comments()` ne renvoie que les commentaires approuvés.
7. Dans `/admin/`, l'action « Approuver les commentaires sélectionnés » les
   rend visibles.

C'est un bon exemple de **flux complet** : formulaire → validation → objet lié →
message utilisateur → redirection → règle d'affichage → modération.

---

## 14. Les tests

```powershell
python manage.py test blog            # toute l'app
python manage.py test blog.tests.test_models   # un seul fichier
python manage.py test blog.tests.test_views.PublicViewsTests.test_pagination  # un seul test
python manage.py test blog -v 2        # verbose : voit chaque test
```

**30 tests** sont répartis en trois fichiers :

- `test_models.py` : génération des slugs unicité, dates de publication,
  managers, `excerpt()`, ordre des articles, commentaires approuvés.
- `test_forms.py` : formulaire valide, introduction obligatoire à la publication,
  message de commentaire trop court, `approved=False` par défaut.
- `test_views.py` : articles publiés seulement, recherche, filtres, pagination,
  visibilité des brouillons, modération des commentaires, permissions (403/404),
  création avec bon auteur, suppression, brouillons par utilisateur.

Quelques outils utilisés :

- `TestCase` fournit un client HTTP (`self.client`), une base de test en mémoire
  et des transactions isolées : chaque test repart d'une base propre.
- `self.client.force_login(user)` simule une connexion sans mot de passe.
- `assertContains` / `assertNotContains` vérifient le HTML rendu.
- `assertRedirects` vérifie le code 302 **et** la cible de la redirection.
- `reverse('blog:post_list')` évite de coder les URLs en dur dans les tests.

Les tests ont permis de détecter deux vrais bugs pendant l'écriture du projet :
l'ordre des motifs d'URL et le conflit `self.post` / `View.post()`. C'est une
bonne illustration de leur utilité.

---

## 15. Pochettes de commandes

| Commande | Effet |
|---|---|
| `python manage.py runserver` | lance le serveur de développement |
| `python manage.py check` | vérifie la cohérence des modèles/config |
| `python manage.py makemigrations` | génère les migrations manquantes |
| `python manage.py migrate` | applique les migrations |
| `python manage.py showmigrations` | liste l'état des migrations |
| `python manage.py sqlmigrate blog 0001` | affiche le SQL d'une migration |
| `python manage.py createsuperuser` | crée un admin |
| `python manage.py seed_demo` | crée les données de démonstration |
| `python manage.py test blog` | lance les tests |
| `python manage.py shell` | console Python avec Django chargé |
| `python manage.py collectstatic` | rassemble les fichiers statiques (prod) |

---

## 16. Exercices dans le shell Django

Ouvrez `python manage.py shell` et essayez :

```python
from blog.models import Post, Category, Comment
from django.contrib.auth import get_user_model
User = get_user_model()

# 1. Compter les articles publiés
Post.objects.published().count()

# 2. Récupérer un article et ses tags
p = Post.objects.published().first()
print(p.title, [tag.name for tag in p.tags.all()])

# 3. Voir la requête SQL générée par un QuerySet
print(Post.objects.published().select_related('author').query)

# 4. Compter les commentaires approuvés par article
from django.db.models import Count
list(Category.objects.annotate(total=Count('posts')).values_list('name', 'total'))

# 5. Créer un article en passant par le modèle
alice = User.objects.get(username='alice')
post = Post.objects.create(
    title='Depuis le shell', author=alice, body='Texte', lead='Intro',
    status=Post.Status.PUBLISHED,
)
print(post.slug, post.published_at, post.get_absolute_url())

# 6. On repasse en brouillon
post.status = Post.Status.DRAFT
post.save()
print(post.published_at)  # None
```

Le `QuerySet` est **paresseux** (lazy) : `.filter()` ne fait pas encore de
requête SQL. Celle-ci part quand on itère, qu'on appelle `.count()`, `.first()`
ou `list()`. `.query` permet de voir le SQL sans l'exécuter.

---

## 17. Pistes pour aller plus loin

Par difficulté croissante :

1. **Ajouter un champ** `views = PositiveIntegerField(default=0)` à `Post`,
   générer la migration, l'incrémenter dans `PostDetailView.get()`, l'afficher.
2. **Archive par mois** : une vue `PostArchiveView` avec
   `published_at__year` / `published_at__month` et des URLs `/archive/2026/11/`.
3. **Flux RSS** avec `django.contrib.syndication.views.Feed`.
4. **Upload d'image de couverture** (`ImageField`, `MEDIA_URL`, `MEDIA_ROOT`)
   et redimensionnement avec Pillow.
5. **API JSON avec Django REST Framework** : `PostSerializer`, `ModelViewSet`,
   pagination, authentification par token.
6. **Recherche plus sérieuse** avec `django.contrib.postgres.search` et
   PostgreSQL (passer de SQLite à PostgreSQL).
7. **Envoi d'email** à l'auteur quand un commentaire est posté (backend console
   puis SMTP réel).
8. **Déploiement** : `DEBUG=False`, vraie `SECRET_KEY`, `ALLOWED_HOSTS`,
   PostgreSQL, `collectstatic`, WhiteNoise ou Nginx, serveur WSGI/ASGI.

---

## 18. Dépannage

| Symptôme | Cause probable / solution |
|---|---|
| `No module named django` | activez le venv puis `pip install -r requirements.txt`. |
| `Table 'blog_post' doesn't exist` | lancez `python manage.py migrate`. |
| `Invalid HTTP_HOST header: 'testserver'` | vous utilisez le client de test hors du lanceur de tests ; ajoutez `testserver` à `ALLOWED_HOSTS` ou passez `SERVER_NAME='localhost'` au client. |
| Page 403 sur un formulaire | balise `{% csrf_token %}` manquante. |
| 404 sur `/post/1/edit/` | vérifiez l'ordre des `path()` dans `blog/urls.py` (voir §6). |
| `TypeError: 'Post' object is not callable` | un attribut nommé `self.post` écrase la méthode `post()` d'une CBV (voir §9). |
| CSS absent | vérifiez `{% load static %}`, `STATICFILES_DIRS` et le chemin `blog/style.css`. |
| Le brouillon n'apparaît pas | connectez-vous avec `alice`; les brouillons sont volontairement invisibles aux anonymes. |
| Commentaire invisible | il attend la modération : approuvez-le dans `/admin/`. |
| Après modification d'un modèle, erreur SQL | `python manage.py makemigrations` puis `python manage.py migrate`. |

---

## 19. Glossaire

| Terme | Définition courte |
|---|---|
| **App** | module Django regroupant modèles, vues, URLs et templates pour une fonctionnalité. |
| **ORM** | couche qui traduit classes Python ↔ tables SQL et requêtes Python ↔ SQL. |
| **Modèle** | classe Python décrivant une table et ses règles. |
| **QuerySet** | représentation paresseuse d'une requête ; chaînable et évaluée tardivement. |
| **Migration** | fichier décrivant une évolution du schéma de base. |
| **Vue** | fonction ou classe qui reçoit une requête et renvoie une réponse HTTP. |
| **CBV** | Class-Based View : vue orientée objet, composée avec des mixins. |
| **Mixin** | classe qui apporte un comportement précis (authentification, message...) à une vue. |
| **Template** | fichier HTML avec balises Django (`{% %}`, `{{ }}`). |
| **Contexte** | dictionnaire de variables transmis au template par la vue. |
| **ModelForm** | formulaire dont les champs et la validation sont dérivés d'un modèle. |
| **CSRF** | protection contre les requêtes forgées : jeton obligatoire dans les formulaires POST. |
| **Middleware** | couche traversée par requêtes/réponses (sessions, auth, sécurité...). |
| **Slug** | version lisible d'un titre pour une URL (`Mon Article !` → `mon-article`). |
| **N+1 requêtes** | anti-pattern : 1 requête pour la liste + N requêtes pour les relations ; évité avec `select_related` / `prefetch_related`. |
| **Static files** | fichiers servis tels quels (CSS, JS, images), par opposition aux templates. |

Bon apprentissage ! Modifiez le code, cassez-le, lisez les erreurs, relancez les
tests : c'est comme ça qu'on comprend vraiment Django.
