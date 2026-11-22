"""Tests des vues : routage, visibilité, permissions et soumissions de formulaires."""

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from blog.models import Category, Comment, Post

User = get_user_model()


class PublicViewsTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(username='alice', password='password12345')
        self.published = Post.objects.create(
            title='Article public',
            lead='Une introduction publique',
            body='Contenu public de l’article',
            author=self.author,
            status=Post.Status.PUBLISHED,
        )
        self.draft = Post.objects.create(
            title='Article secret',
            body='Contenu du brouillon',
            author=self.author,
            status=Post.Status.DRAFT,
        )

    def test_list_only_shows_published_posts(self):
        response = self.client.get(reverse('blog:post_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Article public')
        self.assertNotContains(response, 'Article secret')
        self.assertEqual(list(response.context['posts']), [self.published])

    def test_search_filters_on_title_lead_body_and_tags(self):
        response = self.client.get(reverse('blog:post_list'), {'q': 'publique'})
        self.assertEqual(len(response.context['posts']), 1)

        response = self.client.get(reverse('blog:post_list'), {'q': 'introuvable'})
        self.assertEqual(len(response.context['posts']), 0)
        self.assertContains(response, 'Aucun article')

    def test_category_filter(self):
        category = Category.objects.create(name='Django')
        self.published.category = category
        self.published.save()

        response = self.client.get(category.get_absolute_url())
        self.assertContains(response, 'Article public')
        self.assertEqual(list(response.context['posts']), [self.published])

    def test_detail_page_for_published_post(self):
        response = self.client.get(self.published.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Article public')
        self.assertContains(response, 'Contenu public de l’article')
        self.assertIn('comment_form', response.context)

    def test_draft_is_invisible_to_anonymous_and_strangers(self):
        url = self.draft.get_absolute_url()
        self.assertEqual(self.client.get(url).status_code, 404)

        stranger = User.objects.create_user(username='bob', password='password12345')
        self.client.force_login(stranger)
        self.assertEqual(self.client.get(url).status_code, 404)

        self.client.force_login(self.author)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_unapproved_comments_are_hidden_on_detail_page(self):
        Comment.objects.create(
            post=self.published, author='Modéré ?', email='a@example.com',
            body='Ce commentaire attend la modération', approved=False,
        )
        Comment.objects.create(
            post=self.published, author='Validé', email='b@example.com',
            body='Ce commentaire a été approuvé', approved=True,
        )

        response = self.client.get(self.published.get_absolute_url())
        self.assertNotContains(response, 'Ce commentaire attend la modération')
        self.assertContains(response, 'Ce commentaire a été approuvé')

    def test_about_page(self):
        response = self.client.get(reverse('blog:about'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'À propos de ce projet')

    def test_pagination(self):
        for i in range(7):
            Post.objects.create(
                title=f'Article {i}',
                author=self.author,
                body='x',
                status=Post.Status.PUBLISHED,
            )

        first_page = self.client.get(reverse('blog:post_list'))
        second_page = self.client.get(reverse('blog:post_list'), {'page': 2})

        self.assertTrue(first_page.context['is_paginated'])
        self.assertEqual(len(first_page.context['posts']), 5)
        self.assertEqual(len(second_page.context['posts']), 3)
        self.assertContains(first_page, 'Suivant')


class CommentCreationTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(username='alice', password='password12345')
        self.post = Post.objects.create(
            title='Article ouvert aux commentaires',
            author=self.author,
            body='Du contenu',
            status=Post.Status.PUBLISHED,
        )
        self.url = reverse('blog:comment_create', args=[self.post.pk])

    def test_anonymous_user_can_comment_and_is_redirected(self):
        response = self.client.post(self.url, {
            'author': 'Bob',
            'email': 'bob@example.com',
            'body': 'Un commentaire suffisamment long pour passer la validation.',
        })

        self.assertRedirects(response, self.post.get_absolute_url())
        comment = Comment.objects.get()
        self.assertEqual(comment.post, self.post)
        self.assertEqual(comment.author, 'Bob')
        self.assertFalse(comment.approved)

    def test_invalid_comment_does_not_create_anything(self):
        response = self.client.post(self.url, {
            'author': 'Bob', 'email': 'bob@example.com', 'body': 'court',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Comment.objects.exists())

    def test_cannot_comment_on_a_draft(self):
        draft = Post.objects.create(title='Brouillon', author=self.author, body='x')
        url = reverse('blog:comment_create', args=[draft.pk])
        self.assertEqual(self.client.post(url, {}).status_code, 404)


class AuthorOnlyViewsTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(username='alice', password='password12345')
        self.stranger = User.objects.create_user(username='bob', password='password12345')
        self.post = Post.objects.create(
            title='Titre initial', lead='Intro', body='Contenu', author=self.author
        )

    def test_create_requires_login(self):
        url = reverse('blog:post_create')
        response = self.client.get(url)
        self.assertRedirects(response, f'/accounts/login/?next={url}')

    def test_logged_in_user_can_create_and_becomes_author(self):
        self.client.force_login(self.stranger)
        response = self.client.post(reverse('blog:post_create'), {
            'title': 'Nouvel article',
            'category': '',
            'tags': [],
            'lead': 'Une intro',
            'body': 'Un contenu',
            'status': Post.Status.PUBLISHED,
        })
        created = Post.objects.get(title='Nouvel article')
        self.assertEqual(created.author, self.stranger)
        self.assertRedirects(response, created.get_absolute_url())

    def test_update_is_restricted_to_author(self):
        url = reverse('blog:post_update', args=[self.post.pk])

        self.client.force_login(self.stranger)
        self.assertEqual(self.client.get(url).status_code, 403)

        self.client.force_login(self.author)
        self.assertEqual(self.client.get(url).status_code, 200)
        response = self.client.post(url, {
            'title': 'Titre modifié',
            'category': '',
            'tags': [],
            'lead': 'Intro modifiée',
            'body': 'Contenu modifié',
            'status': Post.Status.DRAFT,
        })
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, 'Titre modifié')
        self.assertRedirects(response, self.post.get_absolute_url())

    def test_delete_is_restricted_to_author(self):
        url = reverse('blog:post_delete', args=[self.post.pk])

        self.client.force_login(self.stranger)
        self.assertEqual(self.client.get(url).status_code, 403)

        self.client.force_login(self.author)
        self.assertEqual(self.client.get(url).status_code, 200)
        response = self.client.post(url)
        self.assertRedirects(response, reverse('blog:post_list'))
        self.assertFalse(Post.objects.filter(pk=self.post.pk).exists())

    def test_draft_list_only_shows_own_drafts(self):
        Post.objects.create(title='Brouillon de Bob', author=self.stranger, body='x')
        url = reverse('blog:post_draft_list')

        response = self.client.get(url)
        self.assertRedirects(response, f'/accounts/login/?next={url}')

        self.client.force_login(self.author)
        response = self.client.get(url)
        titles = [post.title for post in response.context['posts']]
        self.assertEqual(titles, ['Titre initial'])
