from django import forms   # type: ignore
from .models import User, Note
import re


class StudentRegistration(forms.ModelForm):
    # ------------ Champs personnalisés ------------
   class Meta:
        model = User
        fields = ['name', 'last_name', 'CIN', 'email']  # Inclure les champs nécessaires
        # On n'a pas besoin d'ajouter `password` et `confirm_password` manuellement

    # Tu peux aussi ajouter des personnalisations ici si nécessaire
class Meta:
        model  = User
        fields = [
            'name',          # Prénom
            'last_name',     # ➕ Nom
            'CIN',           # ➕ CIN
            'email',
            'password',
            'confirm_password',
        ]
        widgets = {
            'name':      forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'CIN':       forms.TextInput(attrs={'class': 'form-control'}),
            'email':     forms.EmailInput(attrs={'class': 'form-control'}),
        }

    # ------------ VALIDATIONS ------------
def clean_password(self):
        pwd = self.cleaned_data.get('password') or ''

        if not re.search(r'[A-Z]', pwd):
            raise forms.ValidationError("Au moins une lettre majuscule est requise.")

        if not re.search(r'\d', pwd):
            raise forms.ValidationError("Au moins un chiffre est requis.")

        if not re.search(r'[^\w\s]', pwd):
            raise forms.ValidationError("Au moins un caractère spécial est requis.")

        return pwd

            # ------------ VALIDATIONS ------------

def clean_cin(self):
        CIN = (self.cleaned_data.get('CIN') or '').strip()

        # ➜ Règle 1 : exactement 8 chiffres
        if not CIN.isdigit() or len(CIN) != 8:
            raise forms.ValidationError("Le CIN doit contenir exactement 8 chiffres.")

        # ➜ Règle 2 : doit commencer par « 07 »
        if not CIN.startswith("14"):
            raise forms.ValidationError("Le CIN doit commencer par « 14 ».")

        return CIN


def clean(self):
        cleaned = super().clean()
        pwd  = cleaned.get('password')
        cpwd = cleaned.get('confirm_password')

        if pwd and cpwd and pwd != cpwd:
            self.add_error('confirm_password', "Les mots de passe ne correspondent pas.")
        return cleaned
    


# ------------------------------------------------------------------
class NoteForm(forms.ModelForm):
    class Meta:
        model  = Note
        fields = ['etudiant', 'matiere', 'note']
        widgets = {
            'etudiant': forms.Select(attrs={'class': 'form-control'}),
            'matiere':  forms.TextInput(attrs={'class': 'form-control'}),
            'note':     forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': 0,
                'max': 20
            }),
        }

    def clean_note(self):
        note = self.cleaned_data.get('note')
        if note is not None and (note < 0 or note > 20):
            raise forms.ValidationError("La note doit être entre 0 et 20.")
        return note
from django import forms # type: ignore
from .models import Professeur

class ProfesseurEditForm(forms.ModelForm):
    class Meta:
        model = Professeur
        fields = ['nom', 'prenom', 'email', 'matiere', 'photo']

class ChangerMotDePasseForm(forms.Form):
    ancien_mot_de_passe = forms.CharField(widget=forms.PasswordInput, label="Ancien mot de passe")
    nouveau_mot_de_passe = forms.CharField(widget=forms.PasswordInput, label="Nouveau mot de passe")
    confirmer_mot_de_passe = forms.CharField(widget=forms.PasswordInput, label="Confirmer nouveau mot de passe")
from django import forms
from .models import User

class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['name', 'last_name', 'CIN', 'email', 'password']  # Ajoute les champs dont tu as besoin
from django import forms
from .models import Etudiant

class PhotoProfilForm(forms.ModelForm):
    class Meta:
        model = Etudiant  # Utiliser le modèle Etudiant, pas User
        fields = ['photo']
