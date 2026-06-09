from django.db import models

# Create your models here.
class Device(models.Model):
    name = models.CharField(max_length=250)
    ip_address = models.GenericIPAddressField(unique=True)
    location = models.CharField(max_length=255)

    def __str__(self):
        return self.ip_address
    
class Contractors(models.Model):
    name = models.CharField(max_length=255)
    sn = models.CharField(max_length=255, unique=True)
    verifyStyle = models.IntegerField(unique=True, default=1)
    type = models.IntegerField(default=1)
    expiry_date = models.DateField(null=True, blank=True)
    image = models.ImageField(upload_to="contractors", null=True, blank=True)

    def __str__(self):
        return self.sn
    
class ContractorReport(models.Model):
    contractor = models.ForeignKey(
        Contractors,
        on_delete=models.CASCADE,
        related_name='reports'
    )

    infraction_type = models.CharField(max_length=50)
    description = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.contractor.sn