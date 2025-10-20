#!/usr/bin/env python
"""
Sample data creation script for Invoice Management System.

This script creates sample clients, invoices, and invoice items for testing and demonstration purposes.
"""

import os
import sys
import django
from datetime import date, timedelta
from decimal import Decimal

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'invoice_app.settings')
django.setup()

from invoices.models import Client, Invoice, InvoiceItem


def create_sample_clients():
    """Create sample clients."""
    clients_data = [
        {
            'name': 'Acme Corporation',
            'email': 'billing@acme.com',
            'phone': '(555) 123-4567',
            'address': '123 Business Ave\nSuite 100\nNew York, NY 10001'
        },
        {
            'name': 'TechStart Inc.',
            'email': 'accounts@techstart.com',
            'phone': '(555) 987-6543',
            'address': '456 Innovation Drive\nSan Francisco, CA 94105'
        },
        {
            'name': 'Global Solutions Ltd.',
            'email': 'finance@globalsolutions.com',
            'phone': '(555) 456-7890',
            'address': '789 Enterprise Blvd\nChicago, IL 60601'
        },
        {
            'name': 'Creative Agency',
            'email': 'billing@creativeagency.com',
            'phone': '(555) 321-0987',
            'address': '321 Design Street\nLos Angeles, CA 90210'
        },
        {
            'name': 'Small Business Co.',
            'email': 'owner@smallbiz.com',
            'phone': '(555) 654-3210',
            'address': '654 Main Street\nAustin, TX 78701'
        }
    ]
    
    clients = []
    for client_data in clients_data:
        client, created = Client.objects.get_or_create(
            email=client_data['email'],
            defaults=client_data
        )
        clients.append(client)
        if created:
            print(f"Created client: {client.name}")
        else:
            print(f"Client already exists: {client.name}")
    
    return clients


def create_sample_invoices(clients):
    """Create sample invoices."""
    invoices_data = [
        {
            'client_email': 'billing@acme.com',
            'invoice_number': 'INV-2024-001',
            'date': date.today() - timedelta(days=30),
            'due_date': date.today() - timedelta(days=5),
            'status': 'overdue',
            'notes': 'Payment is overdue. Please contact us immediately.'
        },
        {
            'client_email': 'billing@acme.com',
            'invoice_number': 'INV-2024-002',
            'date': date.today() - timedelta(days=15),
            'due_date': date.today() + timedelta(days=15),
            'status': 'sent',
            'notes': 'Thank you for your continued business.'
        },
        {
            'client_email': 'accounts@techstart.com',
            'invoice_number': 'INV-2024-003',
            'date': date.today() - timedelta(days=10),
            'due_date': date.today() + timedelta(days=20),
            'status': 'sent',
            'notes': 'Monthly retainer for software development services.'
        },
        {
            'client_email': 'finance@globalsolutions.com',
            'invoice_number': 'INV-2024-004',
            'date': date.today() - timedelta(days=5),
            'due_date': date.today() + timedelta(days=25),
            'status': 'draft',
            'notes': 'Consulting services for Q1 2024.'
        },
        {
            'client_email': 'billing@creativeagency.com',
            'invoice_number': 'INV-2024-005',
            'date': date.today(),
            'due_date': date.today() + timedelta(days=30),
            'status': 'draft',
            'notes': 'Brand identity design project.'
        },
        {
            'client_email': 'owner@smallbiz.com',
            'invoice_number': 'INV-2024-006',
            'date': date.today() - timedelta(days=20),
            'due_date': date.today() - timedelta(days=10),
            'status': 'paid',
            'notes': 'Payment received. Thank you!'
        }
    ]
    
    invoices = []
    for invoice_data in invoices_data:
        client = Client.objects.get(email=invoice_data['client_email'])
        invoice, created = Invoice.objects.get_or_create(
            invoice_number=invoice_data['invoice_number'],
            defaults={
                'client': client,
                'date': invoice_data['date'],
                'due_date': invoice_data['due_date'],
                'status': invoice_data['status'],
                'notes': invoice_data['notes']
            }
        )
        invoices.append(invoice)
        if created:
            print(f"Created invoice: {invoice.invoice_number}")
        else:
            print(f"Invoice already exists: {invoice.invoice_number}")
    
    return invoices


def create_sample_invoice_items(invoices):
    """Create sample invoice items."""
    items_data = [
        # INV-2024-001 (Overdue)
        {
            'invoice_number': 'INV-2024-001',
            'items': [
                {'description': 'Web Development Services', 'quantity': 40, 'unit_price': 75.00},
                {'description': 'Database Design', 'quantity': 8, 'unit_price': 100.00},
                {'description': 'Testing & QA', 'quantity': 16, 'unit_price': 60.00}
            ]
        },
        # INV-2024-002 (Sent)
        {
            'invoice_number': 'INV-2024-002',
            'items': [
                {'description': 'Monthly Hosting', 'quantity': 1, 'unit_price': 99.00},
                {'description': 'SSL Certificate', 'quantity': 1, 'unit_price': 49.00},
                {'description': 'Backup Service', 'quantity': 1, 'unit_price': 25.00}
            ]
        },
        # INV-2024-003 (Sent)
        {
            'invoice_number': 'INV-2024-003',
            'items': [
                {'description': 'Software Development Retainer', 'quantity': 1, 'unit_price': 5000.00},
                {'description': 'Code Review', 'quantity': 20, 'unit_price': 80.00}
            ]
        },
        # INV-2024-004 (Draft)
        {
            'invoice_number': 'INV-2024-004',
            'items': [
                {'description': 'Strategic Consulting', 'quantity': 24, 'unit_price': 150.00},
                {'description': 'Market Analysis Report', 'quantity': 1, 'unit_price': 2500.00},
                {'description': 'Implementation Planning', 'quantity': 12, 'unit_price': 120.00}
            ]
        },
        # INV-2024-005 (Draft)
        {
            'invoice_number': 'INV-2024-005',
            'items': [
                {'description': 'Logo Design', 'quantity': 1, 'unit_price': 800.00},
                {'description': 'Brand Guidelines', 'quantity': 1, 'unit_price': 1200.00},
                {'description': 'Business Card Design', 'quantity': 1, 'unit_price': 300.00},
                {'description': 'Website Mockups', 'quantity': 5, 'unit_price': 200.00}
            ]
        },
        # INV-2024-006 (Paid)
        {
            'invoice_number': 'INV-2024-006',
            'items': [
                {'description': 'Bookkeeping Services', 'quantity': 1, 'unit_price': 500.00},
                {'description': 'Tax Preparation', 'quantity': 1, 'unit_price': 300.00},
                {'description': 'Financial Reporting', 'quantity': 1, 'unit_price': 200.00}
            ]
        }
    ]
    
    for invoice_data in items_data:
        try:
            invoice = Invoice.objects.get(invoice_number=invoice_data['invoice_number'])
            
            # Clear existing items if any
            invoice.items.all().delete()
            
            # Create new items
            for item_data in invoice_data['items']:
                InvoiceItem.objects.create(
                    invoice=invoice,
                    description=item_data['description'],
                    quantity=Decimal(str(item_data['quantity'])),
                    unit_price=Decimal(str(item_data['unit_price']))
                )
            
            # Update invoice total
            invoice.calculate_total()
            invoice.save(update_fields=['total'])
            
            print(f"Created {len(invoice_data['items'])} items for {invoice.invoice_number}")
            
        except Invoice.DoesNotExist:
            print(f"Invoice {invoice_data['invoice_number']} not found")


def main():
    """Main function to create all sample data."""
    print("Creating sample data for Invoice Management System...")
    print("=" * 50)
    
    # Create clients
    print("\n1. Creating sample clients...")
    clients = create_sample_clients()
    
    # Create invoices
    print("\n2. Creating sample invoices...")
    invoices = create_sample_invoices(clients)
    
    # Create invoice items
    print("\n3. Creating sample invoice items...")
    create_sample_invoice_items(invoices)
    
    print("\n" + "=" * 50)
    print("Sample data creation completed!")
    print(f"Created {len(clients)} clients")
    print(f"Created {len(invoices)} invoices")
    
    # Display summary
    print("\nSummary:")
    for invoice in invoices:
        print(f"  {invoice.invoice_number}: {invoice.client.name} - ${invoice.total} ({invoice.get_status_display()})")
    
    print("\nYou can now:")
    print("1. Run the development server: python manage.py runserver")
    print("2. Visit http://127.0.0.1:8000 to see the invoices")
    print("3. Login to admin at http://127.0.0.1:8000/admin/ (admin/admin123)")


if __name__ == '__main__':
    main()
