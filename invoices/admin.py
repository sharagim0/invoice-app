from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import Client, Invoice, InvoiceItem


class InvoiceItemInline(admin.TabularInline):
    """Inline admin for invoice items."""
    model = InvoiceItem
    extra = 1
    fields = ['description', 'quantity', 'unit_price', 'line_total']
    readonly_fields = ['line_total']

    def get_readonly_fields(self, request, obj=None):
        """Make line_total read-only."""
        return ['line_total']


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    """Admin interface for Client model."""
    list_display = ['name', 'email', 'phone', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'email', 'phone']
    ordering = ['name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    """Admin interface for Invoice model."""
    list_display = ['invoice_number', 'client', 'date', 'due_date', 'total', 'status', 'is_overdue_display']
    list_filter = ['status', 'date', 'due_date', 'created_at']
    search_fields = ['invoice_number', 'client__name', 'client__email']
    ordering = ['-date', '-created_at']
    readonly_fields = ['total', 'created_at', 'updated_at', 'secure_token']
    inlines = [InvoiceItemInline]
    
    fieldsets = (
        ('Invoice Information', {
            'fields': ('client', 'invoice_number', 'date', 'due_date', 'status')
        }),
        ('Financial', {
            'fields': ('total',)
        }),
        ('Additional Information', {
            'fields': ('notes', 'secure_token')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def is_overdue_display(self, obj):
        """Display overdue status with color coding."""
        if obj.is_overdue:
            return format_html('<span style="color: red; font-weight: bold;">Overdue</span>')
        return format_html('<span style="color: green;">On Time</span>')
    is_overdue_display.short_description = 'Overdue Status'

    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        return super().get_queryset(request).select_related('client')

    def save_model(self, request, obj, form, change):
        """Override save to calculate total."""
        super().save_model(request, obj, form, change)
        obj.calculate_total()
        obj.save(update_fields=['total'])


@admin.register(InvoiceItem)
class InvoiceItemAdmin(admin.ModelAdmin):
    """Admin interface for InvoiceItem model."""
    list_display = ['invoice', 'description', 'quantity', 'unit_price', 'line_total']
    list_filter = ['invoice__status', 'invoice__date']
    search_fields = ['description', 'invoice__invoice_number', 'invoice__client__name']
    readonly_fields = ['line_total']

    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        return super().get_queryset(request).select_related('invoice__client')

    def save_model(self, request, obj, form, change):
        """Override save to update invoice total."""
        super().save_model(request, obj, form, change)
        obj.invoice.calculate_total()
        obj.invoice.save(update_fields=['total'])

    def delete_model(self, request, obj):
        """Override delete to update invoice total."""
        invoice = obj.invoice
        super().delete_model(request, obj)
        invoice.calculate_total()
        invoice.save(update_fields=['total'])


# Customize admin site
admin.site.site_header = "Invoice Management System"
admin.site.site_title = "Invoice Admin"
admin.site.index_title = "Welcome to Invoice Management"