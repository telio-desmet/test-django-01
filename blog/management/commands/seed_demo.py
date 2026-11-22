"""Remplit la base avec un jeu de données de démonstration.

Usage : python manage.py seed_demo

La commande est idempotente : vous pouvez la relancer, elle ne duplique pas
les données (elle utilise `get_or_create` et des slugs fixes).
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

from blog.models import Category, Comment, Post, Tag

User = get_user_model()

DEMO_PASSWORD = 'demo12345'


class Command(BaseCommand):
    help = 'Crée des données de démonstration (catégories, tags, articles, commentaires).'

    def handle(self, *args, **options):
        # 1. Comptes de démonstration
        alice, _ = User.objects.get_or_create(
            username='alice',
            defaults={'email': 'alice@example.com', 'is_staff': True, 'is_superuser': True},
        )
        alice.is_staff = True
        alice.is_superuser = True
        alice.set_password(DEMO_PASSWORD)
        alice.save()

        bob, _ = User.objects.get_or_create(
            username='bob', defaults={'email': 'bob@example.com'}
        )
        bob.set_password(DEMO_PASSWORD)
        bob.save()

        # 2. Catégories et tags
        django_cat, _ = Category.objects.get_or_create(
            slug='django', defaults={'name': 'Django', 'description': 'Le framework Web.'}
        )
        python_cat, _ = Category.objects.get_or_create(
            slug='python', defaults={'name': 'Python', 'description': 'Le langage.'}
        )
        orm, _ = Tag.objects.get_or_create(slug='orm', defaults={'name': 'ORM'})
        cbv, _ = Tag.objects.get_or_create(slug='vues-generiques', defaults={'name': 'Vues génériques'})
        debutant, _ = Tag.objects.get_or_create(slug='debutant', defaults={'name': 'Débutant'})

        # 3. Articles
        posts = [
            {
                'slug': 'bienvenue-sur-ce-blog',
                'title': 'Bienvenue sur ce blog Django',
                'lead': 'Un rapide tour d’horizon de ce projet de démonstration et de ce que vous pouvez y faire.',
                'body': (
                    'Ce blog existe pour rendre Django concret.\n\n'
                    'Chaque page que vous voyez correspond à une notion : les articles '
                    'sont des modèles, la page d’accueil est une ListView, le formulaire '
                    'de commentaire est un ModelForm, et les permissions sont gérées par '
                    'des mixins.\n\n'
                    'Ouvrez le README.md et le code de blog/views.py pour suivre le '
                    'chemin d’une requête, du urlpatterns jusqu’au template.'
                ),
                'category': django_cat,
                'author': alice,
                'status': Post.Status.PUBLISHED,
                'tags': [debutant, cbv],
            },
            {
                'slug': 'comprendre-l-orm',
                'title': 'Comprendre l’ORM en 5 minutes',
                'lead': 'Modèles, QuerySets, relations et requêtes : les bases pour arrêter d’écrire du SQL à la main.',
                'body': (
                    'L’ORM (Object-Relational Mapping) traduit des classes Python '
                    'en tables SQL et des appels de méthodes en requêtes.\n\n'
                    'Par exemple, `Post.objects.published()` devient un `SELECT ... '
                    'WHERE status = \'published\'`. Grâce à `select_related()` et '
                    '`prefetch_related()`, on évite de refaire une requête pour chaque '
                    'auteur ou chaque tag affiché.\n\n'
                    'Ouvrez le shell Django (`python manage.py shell`) et essayez '
                    '`Post.objects.published().count()` pour voir ça en direct.'
                ),
                'category': python_cat,
                'author': alice,
                'status': Post.Status.PUBLISHED,
                'tags': [orm, debutant],
            },
            {
                'slug': 'les-vues-basees-sur-classes',
                'title': 'Les vues basées sur des classes',
                'lead': 'ListView, DetailView, CreateView... et comment les composer avec des mixins de permission.',
                'body': (
                    'Une vue générique encapsule un geste fréquent : lister des objets, '
                    'en afficher un, créer, modifier, supprimer.\n\n'
                    'On ajuste son comportement en surchargeant une méthode comme '
                    '`get_queryset()` ou `form_valid()`, et on ajoute des règles avec '
                    'des mixins : `LoginRequiredMixin` exige une connexion, '
                    '`UserPassesTestMixin` vérifie un droit personnalisé.\n\n'
                    'Le projet utilise cette approche pour presque toutes ses pages.'
                ),
                'category': django_cat,
                'author': bob,
                'status': Post.Status.PUBLISHED,
                'tags': [cbv, orm],
            },
            {
                'slug': 'un-brouillon-en-attente',
                'title': 'Un brouillon en attente',
                'lead': '',
                'body': (
                    'Connectez-vous avec le compte alice pour voir cet article : '
                    'les brouillons sont invisibles pour les visiteurs anonymes.'
                ),
                'category': django_cat,
                'author': alice,
                'status': Post.Status.DRAFT,
                'tags': [debutant],
            },
        ]

        for data in posts:
            post, created = Post.objects.get_or_create(
                slug=data['slug'],
                defaults={key: value for key, value in data.items() if key not in ('slug', 'tags')},
            )
            post.tags.set(data['tags'])
            self.stdout.write(f"  Article {'créé' if created else 'déjà présent'} : {post.title}")

        # 4. Commentaires (un visible, un en attente de modération)
        welcome = Post.objects.get(slug='bienvenue-sur-ce-blog')
        Comment.objects.get_or_create(
            post=welcome, author='Camille', email='camille@example.com',
            defaults={
                'body': 'Très bon projet pour comprendre les bases, merci !',
                'approved': True,
            },
        )
        Comment.objects.get_or_create(
            post=welcome, author='Un visiteur', email='visiteur@example.com',
            defaults={
                'body': 'Ce commentaire est en attente : approuvez-le depuis /admin/ pour le voir apparaître.',
                'approved': False,
            },
        )

        self.stdout.write(self.style.SUCCESS('\nDonnées de démonstration prêtes.'))
        self.stdout.write(f'  Comptes : alice / bob  — mot de passe : {DEMO_PASSWORD}')
        self.stdout.write('  alice est superuser : elle peut accéder à /admin/')
