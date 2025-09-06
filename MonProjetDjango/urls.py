from django.contrib import admin  # type: ignore
from django.urls import path  # type: ignore
from etudiant import views
from etudiant.views import (
    export_notes_pdf, export_notes_csv, export_notes_excel,
)
from etudiant.views import admin_login
from django.conf import settings # type: ignore
from django.conf.urls.static import static # type: ignore

urlpatterns = [
    # 👉 Interface admin Django
    path('hidden-admin-234/', admin.site.urls),  # par exemple

    # 👉 Page d'accueil = Ajouter étudiant
    path('', views.home, name='home'),
    path('add/', views.add_show, name='addandshow'),

    # 👉 CRUD Étudiant
    path('delete/<int:id>', views.delete_data, name="deletedata"),
    path('<int:id>', views.update_data, name="updatedata"),

    # 👉 Notes
    path('notes/', views.liste_notes, name="liste_notes"),
    # 👉 Export Notes
    path('export-notes-pdf/', export_notes_pdf, name="export_notes_pdf"),
    path('export/csv/', export_notes_csv, name='export_notes_csv'),
    path('export/excel/', export_notes_excel, name='export_notes_excel'),

    # 👉 Statistiques
    path('statistiques/', views.statistiques_notes, name='statistiques'),
    path('admin/login/', admin_login, name='admin_login'),  
    path('etudiants/', views.liste_etudiants, name='liste_etudiants'),
    

    path('ajouter-etudiant/', views.add_show, name='addandshow'),  # This is where we want the admin to be redirected
    path('admin/', admin.site.urls),  # 👈 Ceci active l'admin Django à /admin/
    path('ajouter-matiere/', views.ajouter_matiere, name='ajouter_matiere'),
    path('matiere/supprimer/<int:matiere_id>/', views.supprimer_matiere, name='supprimer_matiere'),
   
    path('professeur/logout/', views.logout_prof, name='logout_prof'),
    path('professeur/profil/', views.mon_profil, name='mon_profil'),
    path('professeur/editer-profil/', views.edit_profil, name='edit_profil'),
    path('professeur/changer-mot-de-passe/', views.changer_mot_de_passe_professeur, name='changer_mot_de_passe_professeur'),
    path('professeur/liste_notes_prof/', views.liste_notes_prof, name='liste_notes_prof'),
    path('professeur/mot_de_passe_oublie/', views.prof_mot_de_passe_oublie, name='prof_mot_de_passe_oublie'),
    path('professeur/reset_password/<uuid:token>/', views.prof_reset_password, name='prof_reset_password'),
    path('professeur/ajouter-note_prof/', views.ajouter_note_prof, name='ajouter_note_prof'),
    path('professeur/export-notes-pdf/', export_notes_pdf, name='export_notes_pdf'),
    path('supprimer_note_prof/<int:note_id>/', views.supprimer_note_prof, name='supprimer_note_prof'),
    path('modifier_note_prof/<int:note_id>/', views.modifier_note_prof, name='modifier_note_prof'),
    path('admin-panel/professeurs/', views.liste_professeurs, name='liste_professeurs'),
    path('professeur/supprimer/<int:id>/', views.supprimer_professeur, name='supprimer_professeur'),
    path('ajouter_professeur/', views.ajouter_professeur, name='ajouter_professeur'),
    path('modifier_note/<int:etudiant_id>/<int:matiere_id>/', views.modifier_note, name='modifier_note'),
    path('supprimer_note/<int:matiere_id>/', views.supprimer_note, name='supprimer_note'),
    # urls.py
    
    path('etudiant/profil/', views.etudiant_profil, name='etudiant_profil'),
    path('etudiant/changer-mot-de-passe/', views.changer_mot_de_passe_etudiant, name='changer_mot_de_passe_etudiant'),
    path('etudiant/notes/', views.etudiant_notes, name='etudiant_notes'),
    path('etudiant/logout/', views.etudiant_logout, name='etudiant_logout'),
    path('etudiant/modifier-profil_etudiant/', views.modifier_profil_etudiant, name='modifier_profil_etudiant'),

  
    
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
