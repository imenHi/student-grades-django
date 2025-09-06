
# ... tes imports initiaux
from django.shortcuts import render , HttpResponseRedirect # type: ignore
from .forms import StudentRegistration, NoteForm
from .models import Note, User
from django.db.models import Avg # type: ignore
from django.http import HttpResponse # type: ignore
from django.template.loader import get_template # type: ignore
import json
import pandas as pd # type: ignore
from xhtml2pdf import pisa  # type: ignore
from django.shortcuts import render, get_object_or_404, redirect  # type: ignore
from collections import Counter
from django.contrib.auth.decorators import login_required # type: ignore
from django.contrib import messages # type: ignore
from django.db import IntegrityError # type: ignore
from django.core.paginator import Paginator # type: ignore
from django.contrib import messages # type: ignore
import csv
import openpyxl # type: ignore
from openpyxl.utils import get_column_letter # type: ignore
import random
import string
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import redirect, render
from .forms import StudentRegistration
from .models import User
from django.contrib.auth import get_user_model


# views.py
from .forms import UserForm  # Utiliser le formulaire si nécessaire

# CRUD étudiants



from django.core.mail import send_mail
from django.contrib import messages
from django.shortcuts import render, redirect
from .forms import StudentRegistration
from .models import User

def generate_password():
    # Implémentez votre logique de génération de mot de passe ici
    import random
    import string
    length = 8
    characters = string.ascii_letters + string.digits + string.punctuation
    password = ''.join(random.choice(characters) for i in range(length))
    return password
from django.contrib.auth.hashers import make_password
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.contrib import messages
from .forms import StudentRegistration


User = get_user_model()

def add_show(request):
    if request.method == 'POST':
        form = StudentRegistration(request.POST)
        if form.is_valid():
            student = form.save(commit=False)

            # Générer un mot de passe aléatoire
            password = generate_password()

            # Hachage sécurisé avec set_password
            student.set_password(password)

            student.save()

            # Envoyer le mot de passe par email
            subject = 'Bienvenue sur notre plateforme'
            message = f'Bonjour {student.name},\n\nVoici vos identifiants de connexion :\nEmail : {student.email}\nMot de passe : {password}\n\nMerci de rejoindre notre plateforme.'
            recipient_email = student.email

            try:
                send_mail(
                    subject,
                    message,
                    'imenhichri360@gmail.com',  # Expéditeur
                    [recipient_email],
                    fail_silently=False,
                )
                messages.success(request, f"Email envoyé à {student.name}.")
            except Exception as e:
                messages.error(request, f"Erreur lors de l'envoi de l'email : {str(e)}")

            return redirect('addandshow')
        else:
            messages.error(request, "Le formulaire contient des erreurs.")
    else:
        form = StudentRegistration()

    etudiants = User.objects.all()
    return render(request, 'etudiant/admin/addandshow.html', {
        'form': form,
        'etudiants': etudiants
    })


from django.shortcuts import redirect  # type: ignore # تأكد تكون مستوردة

def update_data(request, id):
    pi = User.objects.get(pk=id)
    if request.method == 'POST':
        fm = StudentRegistration(request.POST, instance=pi)
        if fm.is_valid():
            fm.save()
            return redirect('liste_etudiants')  # ✅ يرجعك لواجهة الطلاب
    else:
        fm = StudentRegistration(instance=pi)
    return render(request, 'etudiant/admin/updatestudent.html', {'form': fm})


from django.shortcuts import redirect, get_object_or_404 # type: ignore

def delete_data(request, id):
    if request.method == 'POST':
        pi = get_object_or_404(User, pk=id)
        pi.delete()
        messages.success(request, "Étudiant supprimé avec succès.")
        return redirect('liste_etudiants')  # ✅ يرجّعك لواجهة الطلاب


# Notes
@login_required(login_url='admin_login')  # redirect vers page login si utilisateur non connecté
def liste_notes(request):
    query = request.GET.get('q')
    students = User.objects.all()

    if query:
        students = students.filter(
            Q(name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query) |
            Q(CIN__icontains=query)
        )

    paginator = Paginator(students, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    matieres = Matiere.objects.all()  # Affiche toutes les matières

    students_data = []
    for etudiant in page_obj:
        all_notes = Note.objects.filter(etudiant=etudiant)
        notes_dict = {note.matiere.id: note.note for note in all_notes}

        moyenne = all_notes.aggregate(moy=Avg('note'))['moy']
        mention = "Aucune note" if moyenne is None else (
            "Très Bien" if moyenne >= 16 else
            "Bien" if moyenne >= 14 else
            "Assez Bien" if moyenne >= 12 else
            "Passable" if moyenne >= 10 else "Ajourné"
        )

        students_data.append({
            'id': etudiant.id,
            'name': etudiant.name,
            'last_name': etudiant.last_name,
            'email': etudiant.email,
            'CIN': etudiant.CIN,
            'notes': notes_dict,
            'moyenne': moyenne,
            'mention': mention,
        })

    return render(request, 'etudiant/admin/liste_notes.html', {
        'students_data': students_data,
        'query': query or '',
        'page_obj': page_obj,
        'matieres': matieres,
    })

# Export PDF
def export_notes_pdf(request):
    matieres = Note.objects.values_list('matiere', flat=True).distinct()
    etudiants = User.objects.all()

    data = []
    for etudiant in etudiants:
        notes_dict = {matiere: '-' for matiere in matieres}
        notes = Note.objects.filter(etudiant=etudiant)
        for note in notes:
            notes_dict[note.matiere] = note.note

        moyenne = notes.aggregate(moy=Avg('note'))['moy']
        if moyenne is None:
            mention = "Aucune note"
        elif moyenne >= 16:
            mention = "Très Bien"
        elif moyenne >= 14:
            mention = "Bien"
        elif moyenne >= 12:
            mention = "Assez Bien"
        elif moyenne >= 10:
            mention = "Passable"
        else:
            mention = "Ajourné"

        data.append({
            'name': etudiant.name,
            'last_name': etudiant.last_name,
            'email': etudiant.email,
            'CIN': etudiant.CIN,
            'notes': notes_dict,
            'moyenne': round(moyenne, 2) if moyenne else '-',
            'mention': mention
        })

    template = get_template('etudiant/admin/notes_pdf.html')
    html = template.render({'matieres': matieres, 'etudiants': data})
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="notes_etudiants.pdf"'

    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
        return HttpResponse('Erreur de génération PDF', status=500)
    return response
def export_notes_csv(request):
    notes = Note.objects.select_related('etudiant')
    data = []

    for note in notes:
        etu = note.etudiant
        all_notes = etu.note_set.all()
        moyenne = all_notes.aggregate(moy=Avg('note'))['moy']

        if moyenne is None:
            mention = "Aucune note"
        elif moyenne >= 16:
            mention = "Très Bien"
        elif moyenne >= 14:
            mention = "Bien"
        elif moyenne >= 12:
            mention = "Assez Bien"
        elif moyenne >= 10:
            mention = "Passable"
        else:
            mention = "Ajourné"

        data.append({
            'Étudiant': etu.name,
            'Matière': note.matiere,
            'Note': note.note,
            'Moyenne': round(moyenne, 2) if moyenne else None,
            'Mention': mention
        })

    df = pd.DataFrame(data)
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="notes.csv"'
    df.to_csv(path_or_buf=response, index=False)
    return response
def export_notes_excel(request):
    matieres = Note.objects.values_list('matiere', flat=True).distinct()
    etudiants = User.objects.all()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Notes Étudiants"

    # Headers
    headers = ['Nom', 'Prénom', 'Email', 'CIN'] + list(matieres) + ['Moyenne', 'Mention']
    ws.append(headers)

    for etudiant in etudiants:
        notes_dict = {matiere: '-' for matiere in matieres}
        notes = Note.objects.filter(etudiant=etudiant)
        for note in notes:
            notes_dict[note.matiere] = note.note

        moyenne = notes.aggregate(moy=Avg('note'))['moy']
        if moyenne is None:
            mention = "Aucune note"
        elif moyenne >= 16:
            mention = "Très Bien"
        elif moyenne >= 14:
            mention = "Bien"
        elif moyenne >= 12:
            mention = "Assez Bien"
        elif moyenne >= 10:
            mention = "Passable"
        else:
            mention = "Ajourné"

        row = [
            etudiant.name,
            etudiant.last_name,
            etudiant.email,
            etudiant.CIN,
        ] + [notes_dict[matiere] for matiere in matieres] + [
            round(moyenne, 2) if moyenne else '-',
            mention
        ]
        ws.append(row)

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="notes_etudiants.xlsx"'
    wb.save(response)
    return response

# Statistiques (Image seulement)
@login_required(login_url='admin_login')  # redirect vers page login si utilisateur non connecté
def statistiques_notes(request):
    notes = Note.objects.select_related('etudiant')
    mention_counts = Counter()
    processed_students = set()

    for note in notes:
        etu = note.etudiant

        # éviter de traiter le même étudiant plusieurs fois
        if etu.id not in processed_students:
            processed_students.add(etu.id)

            all_notes = etu.note_set.all()
            moyenne = all_notes.aggregate(moy=Avg('note'))['moy']

            if moyenne is None:
                mention = "Aucune note"
            elif moyenne >= 16:
                mention = "Très Bien"
            elif moyenne >= 14:
                mention = "Bien"
            elif moyenne >= 12:
                mention = "Assez Bien"
            elif moyenne >= 10:
                mention = "Passable"
            else:
                mention = "Ajourné"

            mention_counts[mention] += 1

    context = {
        'labels': json.dumps(list(mention_counts.keys())),
        'data': json.dumps(list(mention_counts.values()))
    }
    return render(request, 'etudiant/admin/statistiques.html', context)

from django.contrib.auth import authenticate, login, logout # type: ignore
from django.contrib.auth.decorators import login_required # type: ignore

# 🔐 Login admin
from django.shortcuts import render, redirect # type: ignore

def admin_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_superuser:
            login(request, user)
            return redirect('addandshow')  # hedhi esm l’url li te7eb yod5el 3liha après login
        else:
            return render(request, 'etudiant/admin/admin_login.html', {'error': 'Identifiants invalides'})
    return render(request, 'etudiant/admin/admin_login.html')
def admin_logout(request):
    logout(request)
    return redirect('admin_login')
from django.contrib.auth.decorators import login_required # type: ignore

@login_required(login_url='admin_login')  # Assure-toi que les pages d'admin sont protégées
def admin_dashboard(request):
    return render(request, 'admin_dashboard.html')  # ou la page que tu veux pour l'admin

from .models import User  # et non Student
def liste_etudiants(request):
    etudiants = User.objects.all()
    return render(request, 'etudiant/admin/etudiants.html', {'etudiants': etudiants})
from django.http import JsonResponse # type: ignore
from .models import User

def get_student_info(request):
    student_id = request.GET.get('student_id')
    try:
        student = User.objects.get(id=student_id)
        data = {
            'last_name': student.last_name,
            'CIN': student.CIN,
            'email': student.email
        }
        return JsonResponse(data)
    except User.DoesNotExist:
        return JsonResponse({'error': 'Étudiant introuvable'}, status=404)


from django.contrib.auth import authenticate, login
from django.shortcuts import redirect, render
from django.contrib import messages
from .models import Professeur, Etudiant, User
from django.contrib.auth.hashers import check_password

def home(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        # 1. Authentification admin (utilisateur Django avec is_staff=True)
        user = authenticate(request, username=email, password=password)
        if user is not None and user.is_staff:
            login(request, user)
            return redirect('addandshow')  # Rediriger vers interface personnalisée admin

        # 2. Authentification professeur
        try:
            prof = Professeur.objects.get(email=email)
            if prof.check_password(password):
                request.session['prof_id'] = prof.id
                return redirect('mon_profil')
        except Professeur.DoesNotExist:
            pass

        # 3. Authentification étudiant avec check_password (fonction)
        try:
            etudiant = User.objects.get(email=email, is_professeur=False, is_superuser=False)
            if check_password(password, etudiant.password):
                request.session['etudiant_id'] = etudiant.id
                return redirect('etudiant_profil')
        except Etudiant.DoesNotExist:
            pass

        # Erreur si rien ne correspond
        messages.error(request, "Email ou mot de passe incorrect")
        return redirect('home')

    return render(request, 'etudiant/home.html')


from django.shortcuts import render # type: ignore


import random
import string
from .models import Professeur

def generate_random_password(length=8):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choices(chars, k=length))

@login_required(login_url='admin_login')  # redirect vers page login si utilisateur non connecté
def ajouter_professeur(request):
    if request.method == 'POST':
        nom = request.POST.get('nom')
        email = request.POST.get('email')
        matiere = request.POST.get('matiere')
        mot_de_passe = generate_random_password()

        professeur = Professeur.objects.create(
            nom=nom,
            email=email,
            matiere=matiere,
            mot_de_passe=mot_de_passe
        )

        return render(request, 'etudiant/professeurs/identifiants_prof.html', {'email': email, 'mot_de_passe': mot_de_passe})

    return render(request, 'etudiant/professeurs/ajouter_professeur.html')


from django.core.mail import send_mail # type: ignore
from django.contrib import messages # type: ignore
from django.shortcuts import render, redirect # type: ignore
from django.contrib.auth.hashers import make_password # type: ignore
import random
import string
from .models import Professeur,Matiere  # Assurez-vous que le modèle Matiere est importé


from django.core.mail import send_mail
from django.contrib.auth.hashers import make_password
from django.contrib import messages
from django.shortcuts import render, redirect
import random
import string
from .models import Professeur, Matiere

from django.core.mail import send_mail
from django.contrib.auth.hashers import make_password
from django.contrib import messages
from django.shortcuts import render, redirect
import random
import string
from .models import Professeur, Matiere

def ajouter_professeur(request):
    matieres = Matiere.objects.all()

    if request.method == 'POST':
        email = request.POST.get('email')
        nom = request.POST.get('nom')
        prenom = request.POST.get('prenom')
        matiere_id = request.POST.get('matiere')  # Récupère la matière sélectionnée par l'admin

        # Vérifie si l'email est déjà utilisé
        if Professeur.objects.filter(email=email).exists():
            messages.error(request, "Ce compte existe déjà.")
            return redirect('ajouter_professeur')

        # Génère un mot de passe aléatoire de 8 caractères
        password = ''.join(random.choices(string.ascii_letters + string.digits, k=8))

        # Hachage du mot de passe avant de le sauvegarder
        hashed_password = make_password(password)

        # Récupère la matière choisie ou la première matière par défaut
        matiere_par_defaut = Matiere.objects.get(id=matiere_id) if matiere_id else Matiere.objects.first()
        if not matiere_par_defaut:
            messages.error(request, "Aucune matière disponible. Ajoutez des matières d'abord.")
            return redirect('ajouter_professeur')

        # Crée le professeur avec le mot de passe haché et la matière sélectionnée
        professeur = Professeur.objects.create(
            email=email,
            nom=nom,
            prenom=prenom,
            password=hashed_password,
            matiere=matiere_par_defaut
        )

        try:
            # Envoie de l'e-mail avec les identifiants
            send_mail(
                subject='Votre compte Professeur',
                message=f"""Bonjour {prenom} {nom},

Votre compte a été créé avec succès.
Email : {email}
Mot de passe : {password}
Matière assignée : {matiere_par_defaut.nom}

Connectez-vous sur la plateforme.

Merci.""",
                from_email='imenhichri360@gmail.com',  # Remplace par ton adresse email réelle
                recipient_list=[email],
                fail_silently=False,
            )
        except Exception as e:
            # Si l'e-mail échoue, supprime le compte créé
            professeur.delete()
            messages.error(request, f"Erreur lors de l'envoi de l'e-mail : {e}")
            return redirect('ajouter_professeur')

        # Affiche un message de succès et reste sur la page d'ajout de professeur
        messages.success(request, "Compte créé avec succès. Le mot de passe a été envoyé par email.")
        return redirect('ajouter_professeur')  # Redirection vers la même page pour rester dessus

    return render(request, 'etudiant/admin/ajouter_professeur.html', {'matieres': matieres})

def test_email(request):
    send_mail(
        'Test Email',
        'Ceci est un test.',
        'imenhichri360@gmail.com',
        ['gyxggbttitgfgiaj'],  # met une adresse que tu peux consulter
        fail_silently=False,
    )
    return HttpResponse("Email envoyé")
from django.shortcuts import redirect # type: ignore
from django.contrib.auth import logout # type: ignore

def logout_prof(request):
    logout(request)
    return redirect('home')  # Assure-toi que 'prof_login' est bien le nom du path de login du professeur

from .models import Matiere
@login_required(login_url='admin_login')  # redirect vers page login si utilisateur non connecté
def ajouter_matiere(request):
    if request.method == 'POST':
        nom = request.POST.get('nom')
        if nom:
            Matiere.objects.create(nom=nom)
            messages.success(request, "Matière ajoutée avec succès.")
            return redirect('ajouter_matiere')
        else:
            messages.error(request, "Le nom de la matière est requis.")

    # ✅ Afficher toutes les matières existantes
    matieres = Matiere.objects.all()
    return render(request, 'etudiant/admin/ajouter_matiere.html', {'matieres': matieres})
from django.shortcuts import get_object_or_404 # type: ignore

def supprimer_matiere(request, matiere_id):
    matiere = get_object_or_404(Matiere, id=matiere_id)
    matiere.delete()
    messages.success(request, "Matière supprimée avec succès.")
    return redirect('ajouter_matiere')
from django.shortcuts import render, redirect # type: ignore
from .models import Professeur

from django.shortcuts import get_object_or_404 # type: ignore

def mon_profil(request):
    if 'prof_id' not in request.session:
        return redirect('prof_login')

    prof_id = request.session['prof_id']
    professeur = get_object_or_404(Professeur, id=prof_id)

    return render(request, 'etudiant/professeurs/mon_profil.html', {'professeur': professeur})


from .models import Professeur
from django.contrib import messages

from django.shortcuts import render, redirect, get_object_or_404


def edit_profil(request):
    if 'prof_id' not in request.session:
        return redirect('prof_login')

    prof = get_object_or_404(Professeur, id=request.session['prof_id'])

    if request.method == 'POST':
        prof.nom = request.POST.get('nom', prof.nom)
        prof.prenom = request.POST.get('prenom', prof.prenom)
        photo = request.FILES.get('photo')
        if photo:
            prof.photo = photo
        prof.save()
        messages.success(request, 'Profil mis à jour avec succès.')
        return redirect('mon_profil')

    return render(request, 'etudiant/professeurs/edit_profil.html', {'professeur': prof})

from django.contrib.auth.hashers import check_password, make_password # type: ignore

def changer_mot_de_passe_professeur(request):

    prof = Professeur.objects.get(id=request.session['prof_id'])

    if request.method == 'POST':
        ancien_mdp = request.POST['ancien_mdp']
        nouveau_mdp = request.POST['nouveau_mdp']
        confirmer = request.POST['confirmer']

        if not check_password(ancien_mdp, prof.password):
            messages.error(request, 'Ancien mot de passe incorrect.')
        elif nouveau_mdp != confirmer:
            messages.error(request, 'Les mots de passe ne correspondent pas.')
        else:
            prof.password = make_password(nouveau_mdp)
            prof.save()
            messages.success(request, 'Mot de passe mis à jour avec succès.')
            return redirect('home')

    return render(request, 'etudiant/professeurs/changer_mot_de_passe.html')
from django.utils.crypto import get_random_string # type: ignore
from django.core.mail import send_mail # type: ignore
from django.conf import settings # type: ignore

from django.core.mail import send_mail
from django.contrib import messages
from django.shortcuts import render, redirect
from django.urls import reverse
from .models import Professeur
import uuid

def prof_mot_de_passe_oublie(request):
    if request.method == 'POST':
        email = request.POST.get('email')  # Utiliser .get() pour éviter KeyError si le champ n'est pas présent
        if not email:
            messages.error(request, "L'email est requis.")
            return redirect('prof_mot_de_passe_oublie')  # Redirection si le champ est vide

        try:
            prof = Professeur.objects.get(email=email)
            token = uuid.uuid4()
            prof.reset_token = token
            prof.save()

            reset_link = request.build_absolute_uri(
                reverse('prof_reset_password', args=[str(token)])
            )

            # Envoi du mail
            send_mail(
                'Réinitialisation de mot de passe',
                f'Cliquez sur ce lien pour réinitialiser votre mot de passe : {reset_link}',
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )

            messages.success(request, 'Un email vous a été envoyé avec un lien de réinitialisation.')
        except Professeur.DoesNotExist:
            messages.error(request, "Cet email n'est pas reconnu.")
        return redirect('prof_login')

    return render(request, 'etudiant/professeurs/mot_de_passe_oublier.html')

from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.hashers import make_password
from .models import Professeur
import secrets
import string

def generate_random_password(length=10):
    characters = string.ascii_letters + string.digits
    return ''.join(secrets.choice(characters) for _ in range(length))

def prof_reset_password(request, token):
    try:
        prof = Professeur.objects.get(reset_token=token)
    except Professeur.DoesNotExist:
        messages.error(request, 'Lien invalide ou expiré.')
        return redirect('prof_login')

    if request.method == 'POST':
        new_password = generate_random_password()

        prof.password = make_password(new_password)
        prof.reset_token = None
        prof.save()

        send_mail(
            'Votre mot de passe a été réinitialisé',
            f'Bonjour {prof.nom},\n\nVotre mot de passe a été réinitialisé avec succès.\nVoici votre nouveau mot de passe : {new_password}\n\nVeuillez le modifier dès votre prochaine connexion.\n\nCordialement,\nL\'équipe admin',
            settings.DEFAULT_FROM_EMAIL,
            [prof.email],
            fail_silently=False,
        )

        messages.success(request, 'Un email contenant votre nouveau mot de passe vous a été envoyé.')
        return redirect('prof_login')

    return render(request, 'etudiant/professeurs/prof_reset_password.html', {'token': token})
from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from .models import Professeur, User, Note

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt


def ajouter_note_prof(request):
    professeur = get_object_or_404(Professeur, id=request.session['prof_id'])
    etudiants = User.objects.all()

    if request.method == 'POST':
        etudiant_id = request.POST.get('etudiant')
        note= request.POST.get('note')

        if etudiant_id and note:
            etudiant = get_object_or_404(User, id=etudiant_id)

            existing_note = Note.objects.filter(etudiant=etudiant, matiere=professeur.matiere).first()
            if existing_note:
                messages.error(request, f"Une note existe déjà pour {etudiant.name} {etudiant.last_name}.")
            else:
                Note.objects.create(
                    etudiant=etudiant,
                    professeur=professeur,
                    matiere=professeur.matiere,
                    note=note
                )
                messages.success(request, f"Note ajoutée avec succès pour {etudiant.name} {etudiant.last_name}.")

        return redirect('liste_notes_prof')

    return render(request, 'etudiant/professeurs/ajouter_note_prof.html', {
        'etudiants': etudiants,
        'professeur': professeur,
    })

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

def liste_notes_prof(request):
    professeur = get_object_or_404(Professeur, id=request.session['prof_id'])
    notes = Note.objects.select_related('etudiant').filter(professeur=professeur)

    context = {
        'notes': notes,
        'professeur': professeur
    }
    return render(request, 'etudiant/professeurs/liste_notes_prof.html', context)
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa

def export_notes_pdf(request):
    if 'prof_id' not in request.session:
        return redirect('prof_login')

    professeur = get_object_or_404(Professeur, id=request.session['prof_id'])
    notes = Note.objects.filter(professeur=professeur)

    template = get_template('etudiant/professeurs/export_notes_pdf.html')
    html = template.render({'notes': notes, 'professeur': professeur})

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="notes_professeur.pdf"'
    pisa.CreatePDF(html, dest=response)
    return response
def supprimer_note_prof(request, note_id):
    if 'prof_id' not in request.session:
        return redirect('prof_login')

    professeur = get_object_or_404(Professeur, id=request.session['prof_id'])
    note = get_object_or_404(Note, id=note_id, professeur=professeur)

    # Supprimer la note
    note.delete()

    messages.success(request, "La note a été supprimée avec succès.")
    return redirect('liste_notes_prof')
def modifier_note_prof(request, note_id):
    if 'prof_id' not in request.session:
        return redirect('prof_login')

    professeur = get_object_or_404(Professeur, id=request.session['prof_id'])
    note = get_object_or_404(Note, id=note_id, professeur=professeur)

    if request.method == 'POST':
        try:
            note_val = float(request.POST.get('note'))
            if 0 <= note_val <= 20:
                note.note = note_val
                note.save()
                messages.success(request, f"Note modifiée avec succès pour {note.etudiant.name} {note.etudiant.last_name}.")
                return redirect('liste_notes_prof')
            else:
                messages.error(request, "La note doit être comprise entre 0 et 20.")
        except (TypeError, ValueError):
            messages.error(request, "Veuillez entrer une note valide.")

    return render(request, 'etudiant/professeurs/modifier_note_prof.html', {
        'note': note,
        'professeur': professeur,
    })

from .models import Professeur

def liste_professeurs(request):
    professeurs = Professeur.objects.all()
    return render(request, 'etudiant/admin/liste_professeurs.html', {'professeurs': professeurs})
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import Professeur

from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import Professeur

# Assurez-vous que seul un admin peut supprimer un professeur
@login_required
@user_passes_test(lambda u: u.is_superuser)  # Assurez-vous que seul un administrateur peut supprimer
def supprimer_professeur(request, id):
    professeur = get_object_or_404(Professeur, id=id)
    
    # Si la méthode est POST, supprimer le professeur
    if request.method == 'POST':
        professeur.delete()
        messages.success(request, "Professeur supprimé avec succès.")
        return redirect('liste_professeurs')  # Redirige vers la liste des professeurs
    
    # Si la méthode est GET, afficher une confirmation avant suppression
    return render(request, 'etudiant/admin/confirmation_suppression.html', {'professeur': professeur})
from django.shortcuts import get_object_or_404, redirect
from .models import Note, User, Matiere

def modifier_note(request, etudiant_id, matiere_id):
    etudiant = get_object_or_404(User, id=etudiant_id)
    matiere = get_object_or_404(Matiere, id=matiere_id)
    note = get_object_or_404(Note, etudiant=etudiant, matiere=matiere)

    if request.method == 'POST':
        # Update la note ici
        note.note = request.POST.get('note')
        note.save()
        return redirect('liste_notes')

    return render(request, 'etudiant/admin/modifier_note.html', {'note': note, 'etudiant': etudiant, 'matiere': matiere})

def supprimer_note(request, etudiant_id, matiere_id):
    etudiant = get_object_or_404(User, id=etudiant_id)
    matiere = get_object_or_404(Matiere, id=matiere_id)
    note = get_object_or_404(Note, etudiant=etudiant, matiere=matiere)
    
    note.delete()
    return redirect('liste_notes')

# views.py


from django.shortcuts import render, redirect
from .models import Etudiant, User  # assure-toi d'importer User

def etudiant_profil(request):
    if 'etudiant_id' not in request.session:
        return redirect('etudiant_login')

    user = User.objects.get(id=request.session['etudiant_id'])

    try:
        etudiant_profile = user.etudiant_profile  # OneToOneField
    except Etudiant.DoesNotExist:
        etudiant_profile = None

    if request.method == 'POST' and 'photo' in request.FILES:
        user.photo = request.FILES['photo']
        user.save()
        return redirect('etudiant_profil')  # recharge la page avec la nouvelle photo

    return render(request, 'etudiant/etudiants/etudiant_profil.html', {
        'user': user,
        'etudiant': etudiant_profile,
    })




from django.contrib.auth.hashers import check_password
from django.contrib.auth.hashers import make_password
from django.contrib import messages
from django.shortcuts import render, redirect
from .models import User  # adapte selon ton import

def changer_mot_de_passe_etudiant(request):
    if 'etudiant_id' not in request.session:
        return redirect('login_etudiant')

    etudiant = User.objects.get(id=request.session['etudiant_id'])

    if request.method == 'POST':
        ancien_mdp = request.POST.get('ancien_mdp')
        nouveau_mdp = request.POST.get('nouveau_mdp')
        confirmer_mdp = request.POST.get('confirmer_mdp')

        # ✅ Vérifier le mot de passe actuel (haché)
        if not check_password(ancien_mdp, etudiant.password):
            messages.error(request, "❌ Ancien mot de passe incorrect.")
        elif nouveau_mdp != confirmer_mdp:
            messages.error(request, "❌ Les mots de passe ne correspondent pas.")
        else:
            # ✅ Hacher le nouveau mot de passe
            etudiant.password = make_password(nouveau_mdp)
            etudiant.save()
            messages.success(request, "✅ Mot de passe changé avec succès.")
            return redirect('etudiant_profil')

    return render(request, 'etudiant/etudiants/changer_mot_de_passe.html', {'etudiant': etudiant})

from django.shortcuts import render, redirect
from .forms import PhotoProfilForm
from django.contrib import messages

def modifier_profil_etudiant(request):
    if 'etudiant_id' not in request.session:
        return redirect('login_etudiant')

    user = User.objects.get(id=request.session['etudiant_id'])
    etudiant, created = Etudiant.objects.get_or_create(user=user)

    if request.method == 'POST':
        form = PhotoProfilForm(request.POST, request.FILES, instance=etudiant)
        if form.is_valid():
            form.save()
            messages.success(request, "Photo mise à jour.")
            return redirect('etudiant_profil')
        else:
            messages.error(request, "Erreur de validation.")
    else:
        form = PhotoProfilForm(instance=etudiant)

    return render(request, 'etudiant/etudiants/modifier_photo.html', {
        'form': form,
        'etudiant': etudiant
    })

def etudiant_notes(request):
    if 'etudiant_id' not in request.session:
        return redirect('etudiant_login')
    etudiant = User.objects.get(id=request.session['etudiant_id'])
    notes = Note.objects.filter(etudiant=etudiant)
    
    # Moyenne
    total = sum([n.note for n in notes])
    count = notes.count()
    moyenne = total / count if count > 0 else 0

    # Mention
    if moyenne >= 16:
        mention = "Très Bien"
    elif moyenne >= 14:
        mention = "Bien"
    elif moyenne >= 12:
        mention = "Assez Bien"
    elif moyenne >= 10:
        mention = "Passable"
    else:
        mention = "Échec"

    # Rang
    all_etudiants = User.objects.filter(is_professeur=False, is_superuser=False)
    moyennes = [(e.id, sum([n.note for n in Note.objects.filter(etudiant=e)]) / Note.objects.filter(etudiant=e).count() if Note.objects.filter(etudiant=e).count() > 0 else 0) for e in all_etudiants]
    sorted_moy = sorted(moyennes, key=lambda x: x[1], reverse=True)
    rang = [e[0] for e in sorted_moy].index(etudiant.id) + 1

    return render(request, 'etudiant/etudiants/notes.html', {
        'etudiant': etudiant,
        'notes': notes,
        'moyenne': round(moyenne, 2),
        'mention': mention,
        'rang': rang
    })

def etudiant_logout(request):
    request.session.flush()
    return redirect('home')