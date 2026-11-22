"""Tests des modèles : règles métier, slugs, relations et managers."""

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from blog.models import Category, Comment, Post, Tag

User = get_user_model()


class CategoryAndTagTests(TestCase):
    def test_slug_is_generated_from_name(self):
        category = Category.objects.create(name="Développement Web")
        tag = Tag.objects.create(name="Python & Django")

        self.assertEqual(category.slug, "developpement-web")
        self.assertEqual(tag.slug, "python-django")

    def test_str_and_absolute_urls(self):
        category = Category.objects.create(name="Django")
        tag = Tag.objects.create(name="ORM")

        self.assertEqual(str(category), "Django")
        self.assertEqual(str(tag), "ORM")
        self.assertEqual(category.get_absolute_url(), reverse('blog:category_posts', args=['django']))
        self.assertEqual(tag.get_absolute_url(), reverse('blog:tag_posts', args=['orm']))


class PostTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(username='alice', password='password12345')

    def test_slug_is_unique_even_with_same_title(self):
        first = Post.objects.create(title='Mon article', author=self.author, body='Contenu 1')
        second = Post.objects.create(title='Mon article', author=self.author, body='Contenu 2')
        third = Post.objects.create(title='Mon article', author=self.author, body='Contenu 3')

        self.assertEqual(first.slug, 'mon-article')
        self.assertEqual(second.slug, 'mon-article-2')
        self.assertEqual(third.slug, 'mon-article-3')

    def test_publishing_sets_published_at_and_draft_clears_it(self):
        post = Post.objects.create(title='Un titre', author=self.author, body='Du texte')
        self.assertIsNone(post.published_at)
        self.assertFalse(post.is_published)

        post.status = Post.Status.PUBLISHED
        post.save()
        self.assertIsNotNone(post.published_at)
        self.assertTrue(post.is_published)
        first_date = post.published_at

        # Un second save ne doit pas écraser la date de publication d'origine.
        post.title = 'Un titre modifié'
        post.save()
        post.refresh_from_db()
        self.assertEqual(post.published_at, first_date)

        post.status = Post.Status.DRAFT
        post.save()
        self.assertIsNone(post.published_at)

    def test_absolute_url_contains_pk_and_slug(self):
        post = Post.objects.create(title='Bonjour le monde', author=self.author, body='...')
        self.assertEqual(
            post.get_absolute_url(),
            reverse('blog:post_detail', args=[post.pk, post.slug]),
        )

    def test_excerpt_falls_back_to_truncated_body(self):
        post = Post.objects.create(title='Titre', author=self.author, body='a' * 300)
        self.assertEqual(len(post.excerpt(length=50)), 50)
        self.assertTrue(post.excerpt(length=50).endswith('…'))

        post.lead = 'Une introduction claire.'
        self.assertEqual(post.excerpt(), 'Une introduction claire.')

    def test_manager_separates_published_and_drafts(self):
        Post.objects.create(title='Publié', author=self.author, status=Post.Status.PUBLISHED, body='x')
        Post.objects.create(title='Brouillon', author=self.author, status=Post.Status.DRAFT, body='y')

        self.assertEqual(Post.objects.published().count(), 1)
        self.assertEqual(Post.objects.drafts().count(), 1)
        self.assertEqual(Post.objects.published().first().title, 'Publié')

    def test_only_approved_comments_are_returned(self):
        post = Post.objects.create(title='Article', author=self.author, body='x')
        Comment.objects.create(post=post, author='Bob', email='bob@example.com', body='Visible', approved=True)
        Comment.objects.create(post=post, author='Eve', email='eve@example.com', body='En attente')

        self.assertEqual(post.comments.count(), 2)
        self.assertEqual(post.approved_comments().count(), 1)
        self.assertEqual(post.approved_comments().first().body, 'Visible')

    def test_ordering_puts_most_recent_published_first(self):
        old = Post.objects.create(
            title='Ancien', author=self.author, body='x', status=Post.Status.PUBLISHED
        )
        recent = Post.objects.create(
            title='Récent', author=self.author, body='y', status=Post.Status.PUBLISHED
        )
        # update() permet de forcer des dates de test sans passer par save()
        # (save() remettrait published_at à now()).
        Post.objects.filter(pk=old.pk).update(
            published_at=timezone.now() - timezone.timedelta(days=2)
        )

        titles = list(Post.objects.values_list('title', flat=True))
        self.assertEqual(titles, ['Récent', 'Ancien'])
