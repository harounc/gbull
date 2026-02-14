from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.core.exceptions import ValidationError
from django.db.models import Q


# UTILISATEUR
class UtilisateurManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("L'email est obligatoire")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'SUPER_ADMIN')

        if extra_fields.get('is_staff') is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get('is_superuser') is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class Utilisateur(AbstractUser):
    username = None  # on supprime username

    ROLE_CHOICES = (
        ('SALARIE', 'Salarié'),
        ('ADMIN_RH', 'Admin RH'),
        ('ADMIN_IT', 'Admin IT'),
        ('SUPER_ADMIN', 'Super Admin'),
    )

    email = models.EmailField(unique=True)
    tel = models.CharField(max_length=20, unique=True, null=True, blank=True)

    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    est_actif = models.BooleanField(default=True)
    cree_le = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = UtilisateurManager()

    def __str__(self):
        return f"{self.email} - {self.role}"


# ENTREPRISE
class Entreprise(models.Model):
    nom = models.CharField(max_length=255, unique=True)
    logo = models.ImageField(upload_to='logos/', null=True, blank=True)

    def __str__(self):
        return self.nom


# CONTRAT
class Contrat(models.Model):
    DOMAINE_CHOICES = (
        ('ST', 'Sous-traitance'),
        ('TT', 'Travail Temporaire'),
    )

    utilisateur = models.ForeignKey(
        Utilisateur,
        on_delete=models.CASCADE,
        related_name='contrats'
    )

    entreprise = models.ForeignKey(
        Entreprise,
        on_delete=models.CASCADE,
        related_name='contrats'
    )

    matricule = models.CharField(max_length=100)
    poste = models.CharField(max_length=255)
    domaine = models.CharField(max_length=2, choices=DOMAINE_CHOICES)

    date_debut = models.DateField()
    date_fin = models.DateField()

    est_actif = models.BooleanField(default=True)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            # Un seul contrat actif par utilisateur
            models.UniqueConstraint(
                fields=['utilisateur'],
                condition=models.Q(est_actif=True),
                name='unique_contrat_actif_par_utilisateur'
            ),
            # Matricule unique uniquement si actif
            models.UniqueConstraint(
                fields=['matricule'],
                condition=models.Q(est_actif=True),
                name='unique_matricule_actif'
            )
        ]

    def clean(self):
        # Empêche de créer un contrat pour un utilisateur non salarié
        if self.utilisateur.role != 'SALARIE':
            raise ValidationError("Seul un utilisateur SALARIE peut avoir un contrat.")

    def __str__(self):
        return f"{self.matricule} - {self.utilisateur.email}"


# BULLETIN
class Bulletin(models.Model):
    contrat = models.ForeignKey(
        Contrat,
        on_delete=models.CASCADE,
        related_name='bulletins'
    )

    entreprise = models.ForeignKey(
        Entreprise,
        on_delete=models.CASCADE
    )

    annee = models.IntegerField()
    mois = models.IntegerField()

    fichier_pdf = models.FileField(upload_to='bulletins/')

    publie = models.BooleanField(default=False)
    publie_le = models.DateTimeField(null=True, blank=True)
    vu_le = models.DateTimeField(null=True, blank=True)

    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('contrat', 'annee', 'mois')

    def __str__(self):
        return f"Bulletin {self.mois}/{self.annee} - {self.contrat.matricule}"
