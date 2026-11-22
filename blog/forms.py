"""Formulaires du blog.

Un ModelForm construit un formulaire à partir d'un modèle : les champs,
les types de validation et les messages d'erreur sont déduits du modèle,
puis on peut les personnaliser ici.
"""

from django import forms

from .models import Comment, Post


class PostForm(forms.ModelForm):
    """Création / édition d'un article."""

    class Meta:
        model = Post
        # On choisit explicitement les champs exposés :
        # `author`, `slug` et les dates sont gérés automatiquement par la vue/le modèle.
        fields = ['title', 'category', 'tags', 'lead', 'body', 'status']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Titre de l’article'}),
            'lead': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Résumé affiché en liste'}),
            'body': forms.Textarea(attrs={'rows': 14, 'placeholder': 'Votre article en texte brut...'}),
        }
        help_texts = {
            'tags': 'Maintenez Ctrl (ou Cmd) pour en sélectionner plusieurs.',
            'status': 'Un brouillon n’est visible que par son auteur.',
        }

    def clean(self):
        """Validation qui porte sur plusieurs champs à la fois.

        Ici : un article publié doit avoir une introduction.
        """
        cleaned_data = super().clean()
        status = cleaned_data.get('status')
        lead = cleaned_data.get('lead')

        if status == Post.Status.PUBLISHED and not lead:
            self.add_error(
                'lead',
                'Une introduction est obligatoire pour publier un article.',
            )

        return cleaned_data


class CommentForm(forms.ModelForm):
    """Formulaire public de commentaire (pas besoin d'être connecté)."""

    class Meta:
        model = Comment
        fields = ['author', 'email', 'body']
        widgets = {
            'author': forms.TextInput(attrs={'placeholder': 'Votre nom'}),
            'email': forms.EmailInput(attrs={'placeholder': 'vous@exemple.fr'}),
            'body': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Votre commentaire...'}),
        }
        labels = {
            'author': 'Nom',
            'email': 'Email',
            'body': 'Message',
        }

    def clean_body(self):
        """Validation d'un seul champ : la méthode `clean_<nom_du_champ>`."""
        body = self.cleaned_data['body'].strip()
        if len(body) < 10:
            raise forms.ValidationError('Votre message doit contenir au moins 10 caractères.')
        return body
