from django.db import models
from device.models import Contractors
# Create your models here.
class AttendanceRecord(models.Model):
    contractor = models.ForeignKey(
        Contractors,
        on_delete=models.CASCADE,
        related_name="attendance_records"
    )

    person_name = models.CharField(max_length=255)
    person_sn = models.CharField(max_length=255)

    create_time = models.DateTimeField()

    check_img_url = models.TextField(
        null=True,
        blank=True
    )

    device_ip = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-create_time"]

    def __str__(self):
        return f"{self.person_name} - {self.create_time}"