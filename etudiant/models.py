from django.db import models  # type: ignore

class Matiere(models.Model):
    nom = models.CharField(max_length=100)

    def __str__(self):
        return self.nom

from django.db import models
from django.contrib.auth.hashers import make_password, check_password

class User(models.Model):
    name       = models.CharField(max_length=100)
    last_name  = models.CharField(max_length=100)
    CIN        = models.CharField(max_length=8, unique=True)
    email      = models.EmailField(unique=True)
    password   = models.CharField(max_length=255)  # لتخزين كلمة مرور مشفرة
    is_professeur = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} {self.last_name}"

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)

import uuid
class Professeur(models.Model):
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100, blank=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)  # hash password
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE)
    photo = models.ImageField(upload_to='photos/', blank=True, null=True)
    reset_token = models.UUIDField(null=True, blank=True)

    def __str__(self):
        return f"{self.prenom} {self.nom}"

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)


class Note(models.Model):
    etudiant = models.ForeignKey(User, on_delete=models.CASCADE)
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE)
    note = models.FloatField()
    professeur = models.ForeignKey(Professeur, on_delete=models.CASCADE)
    date_creation = models.DateTimeField(auto_now_add=True)  # Doit être présent

    def __str__(self):
        return f"{self.etudiant.name} - {self.matiere}: {self.note}"
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=User)
def create_professor_profile(sender, instance, created, **kwargs):
    if created and getattr(instance, 'is_professor', False):  # ou instance.role == 'prof'
        ProfessorProfile.objects.create(user=instance) # type: ignore
from django.db import models
from django.contrib.auth.hashers import check_password
from .models import User  # إذا `User` في نفس الملف تنجم تشيلها

class Etudiant(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='etudiant_profile')
    photo = models.ImageField(upload_to='photos/', null=True, blank=True)

    def __str__(self):
        return f"{self.user.name} {self.user.last_name} {self.user.email}"
    def set_password(self, raw_password):
        self.user.password = make_password(raw_password)
    def check_password(self, raw_password):
        return check_password(raw_password, self.user.password)
