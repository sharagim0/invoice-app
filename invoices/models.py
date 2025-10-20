from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from decimal import Decimal
import uuid


class Client(models.Model):
    """Client model for storing customer information."""
    name = models.CharField(max_length=200, help_text="Client's full name")
    email = models.EmailField(help_text="Client's email address")
    phone = models.CharField(max_length=20, blank=True, help_text="Client's phone number")
    address = models.TextField(help_text="Client's full address")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Invoice(models.Model):
    """Invoice model for storing invoice information."""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('sent', 'Sent'),
        ('paid', 'Paid'),
        ('overdue', 'Overdue'),
        ('cancelled', 'Cancelled'),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='invoices')
    invoice_number = models.CharField(max_length=50, unique=True, help_text="Unique invoice number")
    date = models.DateField(default=timezone.now, help_text="Invoice date")
    due_date = models.DateField(help_text="Payment due date")
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0, 
                               validators=[MinValueValidator(Decimal('0.00'))],
                               help_text="Total invoice amount")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    notes = models.TextField(blank=True, help_text="Additional notes")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    secure_token = models.UUIDField(default=uuid.uuid4, unique=True, 
                                   help_text="Secure token for public access")

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"Invoice {self.invoice_number} - {self.client.name}"

    def calculate_total(self):
        """Calculate total from invoice items."""
        if self.pk:  # Only calculate if invoice is already saved
            total = sum(item.line_total for item in self.items.all())
            self.total = total
            return total
        return Decimal('0.00')

    def save(self, *args, **kwargs):
        """Override save to calculate total."""
        super().save(*args, **kwargs)
        # Calculate total after saving to ensure we have a primary key
        if self.pk:
            self.calculate_total()
            super().save(update_fields=['total'])

    @property
    def is_overdue(self):
        """Check if invoice is overdue."""
        return self.status != 'paid' and self.due_date < timezone.now().date()

    def mark_as_overdue(self):
        """Mark invoice as overdue if due date has passed."""
        if self.is_overdue and self.status not in ['paid', 'cancelled']:
            self.status = 'overdue'
            self.save(update_fields=['status'])


class InvoiceItem(models.Model):
    """Invoice item model for storing line items."""
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='items')
    description = models.CharField(max_length=500, help_text="Item description")
    quantity = models.DecimalField(max_digits=10, decimal_places=2, 
                                  validators=[MinValueValidator(Decimal('0.01'))],
                                  help_text="Item quantity")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2,
                                    validators=[MinValueValidator(Decimal('0.00'))],
                                    help_text="Price per unit")
    line_total = models.DecimalField(max_digits=10, decimal_places=2, 
                                    validators=[MinValueValidator(Decimal('0.00'))],
                                    help_text="Line total (quantity × unit_price)")

    class Meta:
        ordering = ['id']

    def __str__(self):
        return f"{self.description} - {self.quantity} × {self.unit_price}"

    def save(self, *args, **kwargs):
        """Override save to calculate line total."""
        self.line_total = self.quantity * self.unit_price
        super().save(*args, **kwargs)
        # Update invoice total when item is saved
        self.invoice.calculate_total()
        self.invoice.save(update_fields=['total'])

    def delete(self, *args, **kwargs):
        """Override delete to update invoice total."""
        invoice = self.invoice
        super().delete(*args, **kwargs)
        # Update invoice total when item is deleted
        invoice.calculate_total()
        invoice.save(update_fields=['total'])