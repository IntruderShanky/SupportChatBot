from django.contrib.auth.models import AbstractUser
from django.core.files.storage import FileSystemStorage
from django.db import models

from SupportChat.settings import UPLOAD_ROOT

upload_storage = FileSystemStorage(location=UPLOAD_ROOT, base_url='/media')


class User(AbstractUser):
    USER_TYPE_ADMIN = 1
    USER_TYPE_MANAGER = 10
    USER_TYPE_HR = 20

    UserTypeDict = {
        USER_TYPE_ADMIN: "Admin",
        USER_TYPE_MANAGER: "General Manager",
        USER_TYPE_HR: "HR",
    }

    USER_TYPE_CHOICES = (
        (USER_TYPE_ADMIN, UserTypeDict[USER_TYPE_ADMIN]),
        (USER_TYPE_HR, UserTypeDict[USER_TYPE_HR]),
        (USER_TYPE_MANAGER, UserTypeDict[USER_TYPE_MANAGER]),
    )

    GENDER_CHOICES = (("Male", "Male"), ("Female", "Female"), ("Others", "Others"))

    user_type = models.PositiveSmallIntegerField(choices=USER_TYPE_CHOICES, default=USER_TYPE_ADMIN,
                                                 verbose_name="Job Role")
    email = models.EmailField(unique=True, null=False)
    mobile = models.CharField(max_length=15)
    profile_image = models.ImageField(upload_to='profile_pic', storage=upload_storage, null=True, blank=True)
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES)
    date_of_birth = models.DateField(null=True, blank=True)

    def __str__(self):
        return f'{str(self.email)} ({str(self.first_name)} {str(self.last_name)})'

    def save(self, *args, **kwargs):
        if self.is_superuser:
            super().save(*args, **kwargs)
            return
        if self.id is None:
            if self.username is None:
                self.username = self.email.lower()
        super(User, self).save(*args, **kwargs)

    class Meta:
        ordering = ('first_name',)
