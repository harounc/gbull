from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Utilisateur, Entreprise, Contrat, Bulletin


class UtilisateurAdmin(UserAdmin):
    model = Utilisateur
    list_display = ('email', 'role', 'is_staff', 'is_active')
    list_filter = ('role',)

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Informations personnelles', {'fields': ('tel',)}),
        ('Rôles', {'fields': ('role',)}),
        ('Permissions', {'fields': ('is_staff', 'is_superuser', 'is_active')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'role'),
        }),
    )

    ordering = ('email',)


admin.site.register(Utilisateur, UtilisateurAdmin)
admin.site.register(Entreprise)
admin.site.register(Contrat)
admin.site.register(Bulletin)
