"""Tests des formulaires et de leurs règles de validation."""

from django.contrib.auth import get_user_model
from django.test import TestCase

from blog.forms import CommentForm, PostForm
from blog.models import Category, Comment, Post, Tag

User = get_user_model()


class PostFormTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='writer', password='password12345')
        self.category = Category.objects.create(name='Django')
        self.tag = Tag.objects.create(name='ORM')

    def test_valid_form(self):
        data = {
            'title': 'Un article complet',
            'category': self.category.pk,
            'tags': [self.tag.pk],
            'lead': 'Une introduction.',
            'body': 'Le contenu de l’article.',
            'status': Post.Status.PUBLISHED,
        }
        form = PostForm(data=data)
        self.assertTrue(form.is_valid(), form.errors)

    def test_published_post_requires_a_lead(self):
        data = {
            'title': 'Sans introduction',
            'category': '',
            'tags': [],
            'lead': '',
            'body': 'Du contenu quand même.',
            'status': Post.Status.PUBLISHED,
        }
        form = PostForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('lead', form.errors)

    def test_draft_does_not_require_a_lead(self):
        data = {
            'title': 'Brouillon rapide',
            'category': '',
            'tags': [],
            'lead': '',
            'body': 'Que quelques mots.',
            'status': Post.Status.DRAFT,
        }
        form = PostForm(data=data)
        self.assertTrue(form.is_valid(), form.errors)


class CommentFormTests(TestCase):
    def test_short_message_is_rejected(self):
        form = CommentForm(data={
            'author': 'Bob',
            'email': 'bob@example.com',
            'body': 'Court',
        })
        self.assertFalse(form.is_valid())
        self.assertIn('body', form.errors)

    def test_valid_comment_form(self):
        form = CommentForm(data={
            'author': 'Bob',
            'email': 'bob@example.com',
            'body': 'Un commentaire suffisamment long pour être accepté.',
        })
        self.assertTrue(form.is_valid(), form.errors)
        comment = form.save(commit=False)
        self.assertFalse(comment.approved)  # modération par défaut
        self.assertEqual(Comment.objects.count(), 0)  # commit=False : rien en BDD
