from django.db import models

class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # The dashboard inbox orders by -sent_at on every visit; the
        # index lets the database read newest-first without a sort.
        indexes = [models.Index(fields=["sent_at"])]

    def __str__(self):
        return f"{self.name} - {self.email}"

