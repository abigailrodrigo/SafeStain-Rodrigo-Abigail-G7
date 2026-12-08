from django.contrib.auth.models import AbstractUser
from django.db import models
 
class CustomUser(AbstractUser):
    class Role(models.TextChoices):
        USER = "USER", "User"
        ADMIN = "ADMIN", "Admin"

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.USER,
    )

    email = models.EmailField(unique=True)
    skin_type = models.CharField(max_length=20, blank=True, null=True)
    skin_triggers = models.TextField(blank=True) 
    
    def __str__(self):
        return self.username
 
 
class DiaryEntry(models.Model):
    RATING_CHOICES = (
        ('Happy', 'Happy'),
        ('Okay', 'Okay'),
        ('Sad', 'Sad'),
    )

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    entry_date = models.DateField(auto_now_add=True)
    skin_rating = models.CharField(max_length=10, choices=RATING_CHOICES)
 
    def __str__(self):
        return f"{self.user.username} - {self.entry_date} - {self.skin_rating}"
 
 
class Product(models.Model):
    SAFETY_CHOICES = (
        ('Red', 'Red'),
        ('Yellow', 'Yellow'),
        ('Green', 'Green'),
    )

    name = models.CharField(max_length=200)
    brand = models.CharField(max_length=100)

    ingredients = models.TextField()
    safety_result = models.CharField(
        max_length=10,
        choices=SAFETY_CHOICES,
        default='Green',
        db_index=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.brand} - {self.name}"
 