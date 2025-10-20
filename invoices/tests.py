from django.test import TestCase, Client as TestClient
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal
from datetime import date, timedelta
from .models import Client, Invoice, InvoiceItem
from .forms import InvoiceForm, InvoiceItemForm, ClientForm
import json


class ClientModelTest(TestCase):
    """Test cases for Client model."""
    
    def setUp(self):
        self.client_obj = Client.objects.create(
            name="John Doe",
            email="john@example.com",
            phone="123-456-7890",
            address="123 Main St, City, State 12345"
        )
    
    def test_client_creation(self):
        """Test client creation."""
        self.assertEqual(self.client_obj.name, "John Doe")
        self.assertEqual(self.client_obj.email, "john@example.com")
        self.assertEqual(self.client_obj.phone, "123-456-7890")
        self.assertTrue(self.client_obj.created_at)
        self.assertTrue(self.client_obj.updated_at)
    
    def test_client_str_representation(self):
        """Test client string representation."""
        self.assertEqual(str(self.client_obj), "John Doe")
    
    def test_client_ordering(self):
        """Test client ordering by name."""
        client2 = Client.objects.create(
            name="Alice Smith",
            email="alice@example.com",
            address="456 Oak Ave"
        )
        clients = Client.objects.all()
        self.assertEqual(clients[0], client2)  # Alice should come first
        self.assertEqual(clients[1], self.client_obj)


class InvoiceModelTest(TestCase):
    """Test cases for Invoice model."""
    
    def setUp(self):
        self.client_obj = Client.objects.create(
            name="John Doe",
            email="john@example.com",
            address="123 Main St"
        )
        self.invoice = Invoice.objects.create(
            client=self.client_obj,
            invoice_number="INV-001",
            date=date.today(),
            due_date=date.today() + timedelta(days=30),
            status="draft"
        )
    
    def test_invoice_creation(self):
        """Test invoice creation."""
        self.assertEqual(self.invoice.invoice_number, "INV-001")
        self.assertEqual(self.invoice.client, self.client_obj)
        self.assertEqual(self.invoice.status, "draft")
        self.assertEqual(self.invoice.total, Decimal('0.00'))
        self.assertTrue(self.invoice.secure_token)
    
    def test_invoice_str_representation(self):
        """Test invoice string representation."""
        expected = f"Invoice {self.invoice.invoice_number} - {self.client_obj.name}"
        self.assertEqual(str(self.invoice), expected)
    
    def test_invoice_calculate_total(self):
        """Test invoice total calculation."""
        # Add invoice items
        InvoiceItem.objects.create(
            invoice=self.invoice,
            description="Test Item 1",
            quantity=Decimal('2.00'),
            unit_price=Decimal('10.00')
        )
        InvoiceItem.objects.create(
            invoice=self.invoice,
            description="Test Item 2",
            quantity=Decimal('1.00'),
            unit_price=Decimal('15.00')
        )
        
        # Calculate total
        total = self.invoice.calculate_total()
        expected_total = Decimal('35.00')  # 2*10 + 1*15
        self.assertEqual(total, expected_total)
        self.assertEqual(self.invoice.total, expected_total)
    
    def test_invoice_is_overdue(self):
        """Test invoice overdue status."""
        # Create overdue invoice
        overdue_invoice = Invoice.objects.create(
            client=self.client_obj,
            invoice_number="INV-002",
            date=date.today() - timedelta(days=10),
            due_date=date.today() - timedelta(days=5),
            status="sent"
        )
        
        self.assertTrue(overdue_invoice.is_overdue)
        self.assertFalse(self.invoice.is_overdue)
    
    def test_invoice_mark_as_overdue(self):
        """Test marking invoice as overdue."""
        overdue_invoice = Invoice.objects.create(
            client=self.client_obj,
            invoice_number="INV-003",
            date=date.today() - timedelta(days=10),
            due_date=date.today() - timedelta(days=5),
            status="sent"
        )
        
        overdue_invoice.mark_as_overdue()
        self.assertEqual(overdue_invoice.status, "overdue")


class InvoiceItemModelTest(TestCase):
    """Test cases for InvoiceItem model."""
    
    def setUp(self):
        self.client_obj = Client.objects.create(
            name="John Doe",
            email="john@example.com",
            address="123 Main St"
        )
        self.invoice = Invoice.objects.create(
            client=self.client_obj,
            invoice_number="INV-001",
            date=date.today(),
            due_date=date.today() + timedelta(days=30)
        )
    
    def test_invoice_item_creation(self):
        """Test invoice item creation."""
        item = InvoiceItem.objects.create(
            invoice=self.invoice,
            description="Test Item",
            quantity=Decimal('2.00'),
            unit_price=Decimal('10.00')
        )
        
        self.assertEqual(item.description, "Test Item")
        self.assertEqual(item.quantity, Decimal('2.00'))
        self.assertEqual(item.unit_price, Decimal('10.00'))
        self.assertEqual(item.line_total, Decimal('20.00'))
    
    def test_invoice_item_line_total_calculation(self):
        """Test line total calculation on save."""
        item = InvoiceItem(
            invoice=self.invoice,
            description="Test Item",
            quantity=Decimal('3.00'),
            unit_price=Decimal('15.50')
        )
        item.save()
        
        expected_total = Decimal('46.50')  # 3 * 15.50
        self.assertEqual(item.line_total, expected_total)
    
    def test_invoice_item_updates_invoice_total(self):
        """Test that item save updates invoice total."""
        item = InvoiceItem.objects.create(
            invoice=self.invoice,
            description="Test Item",
            quantity=Decimal('2.00'),
            unit_price=Decimal('25.00')
        )
        
        # Refresh invoice from database
        self.invoice.refresh_from_db()
        self.assertEqual(self.invoice.total, Decimal('50.00'))
    
    def test_invoice_item_deletion_updates_invoice_total(self):
        """Test that item deletion updates invoice total."""
        item = InvoiceItem.objects.create(
            invoice=self.invoice,
            description="Test Item",
            quantity=Decimal('2.00'),
            unit_price=Decimal('25.00')
        )
        
        # Delete item
        item.delete()
        
        # Refresh invoice from database
        self.invoice.refresh_from_db()
        self.assertEqual(self.invoice.total, Decimal('0.00'))


class ClientFormTest(TestCase):
    """Test cases for ClientForm."""
    
    def test_valid_client_form(self):
        """Test valid client form."""
        form_data = {
            'name': 'John Doe',
            'email': 'john@example.com',
            'phone': '123-456-7890',
            'address': '123 Main St, City, State 12345'
        }
        form = ClientForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_invalid_client_form_missing_required_fields(self):
        """Test invalid client form with missing required fields."""
        form_data = {
            'name': 'John Doe',
            # Missing email and address
        }
        form = ClientForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)
        self.assertIn('address', form.errors)
    
    def test_invalid_client_form_invalid_email(self):
        """Test invalid client form with invalid email."""
        form_data = {
            'name': 'John Doe',
            'email': 'invalid-email',
            'address': '123 Main St'
        }
        form = ClientForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)


class InvoiceFormTest(TestCase):
    """Test cases for InvoiceForm."""
    
    def setUp(self):
        self.client_obj = Client.objects.create(
            name="John Doe",
            email="john@example.com",
            address="123 Main St"
        )
    
    def test_valid_invoice_form(self):
        """Test valid invoice form."""
        form_data = {
            'client': self.client_obj.id,
            'invoice_number': 'INV-001',
            'date': date.today(),
            'due_date': date.today() + timedelta(days=30),
            'status': 'draft'
        }
        form = InvoiceForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_invalid_invoice_form_missing_required_fields(self):
        """Test invalid invoice form with missing required fields."""
        form_data = {
            'client': self.client_obj.id,
            # Missing invoice_number, date, due_date
        }
        form = InvoiceForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('invoice_number', form.errors)
        self.assertIn('date', form.errors)
        self.assertIn('due_date', form.errors)


class InvoiceViewsTest(TestCase):
    """Test cases for invoice views."""
    
    def setUp(self):
        self.client = TestClient()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client_obj = Client.objects.create(
            name="John Doe",
            email="john@example.com",
            address="123 Main St"
        )
        self.invoice = Invoice.objects.create(
            client=self.client_obj,
            invoice_number="INV-001",
            date=date.today(),
            due_date=date.today() + timedelta(days=30),
            status="draft"
        )
    
    def test_invoice_list_view(self):
        """Test invoice list view."""
        response = self.client.get(reverse('invoices:invoice_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.invoice.invoice_number)
    
    def test_invoice_detail_view(self):
        """Test invoice detail view."""
        response = self.client.get(reverse('invoices:invoice_detail', args=[self.invoice.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.invoice.invoice_number)
        self.assertContains(response, self.client_obj.name)
    
    def test_invoice_pdf_view(self):
        """Test invoice PDF view."""
        # Create a user and login to avoid authentication issues
        user, created = User.objects.get_or_create(username='testuser', defaults={'password': 'testpass123'})
        self.client.force_login(user)
        
        response = self.client.get(reverse('invoices:invoice_pdf', args=[self.invoice.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
    
    def test_invoice_public_pdf_view(self):
        """Test invoice public PDF view with token."""
        # Test with token parameter
        response = self.client.get(reverse('invoices:invoice_pdf', args=[self.invoice.pk]) + f'?token={self.invoice.secure_token}')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
    
    def test_invoice_create_view_requires_login(self):
        """Test that invoice create view requires login."""
        response = self.client.get(reverse('invoices:invoice_create'))
        self.assertEqual(response.status_code, 302)  # Redirect to login
    
    def test_invoice_create_view_authenticated(self):
        """Test invoice create view when authenticated."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('invoices:invoice_create'))
        self.assertEqual(response.status_code, 200)
    
    def test_invoice_edit_view_requires_login(self):
        """Test that invoice edit view requires login."""
        response = self.client.get(reverse('invoices:invoice_edit', args=[self.invoice.pk]))
        self.assertEqual(response.status_code, 302)  # Redirect to login
    
    def test_invoice_delete_view_requires_login(self):
        """Test that invoice delete view requires login."""
        response = self.client.get(reverse('invoices:invoice_delete', args=[self.invoice.pk]))
        self.assertEqual(response.status_code, 302)  # Redirect to login


class ClientViewsTest(TestCase):
    """Test cases for client views."""
    
    def setUp(self):
        self.client = TestClient()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client_obj = Client.objects.create(
            name="John Doe",
            email="john@example.com",
            address="123 Main St"
        )
    
    def test_client_list_view(self):
        """Test client list view."""
        response = self.client.get(reverse('invoices:client_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.client_obj.name)
    
    def test_client_detail_view(self):
        """Test client detail view."""
        response = self.client.get(reverse('invoices:client_detail', args=[self.client_obj.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.client_obj.name)
        self.assertContains(response, self.client_obj.email)
    
    def test_client_create_view_requires_login(self):
        """Test that client create view requires login."""
        response = self.client.get(reverse('invoices:client_create'))
        self.assertEqual(response.status_code, 302)  # Redirect to login
    
    def test_client_edit_view_requires_login(self):
        """Test that client edit view requires login."""
        response = self.client.get(reverse('invoices:client_edit', args=[self.client_obj.pk]))
        self.assertEqual(response.status_code, 302)  # Redirect to login


class InvoiceSearchTest(TestCase):
    """Test cases for invoice search functionality."""
    
    def setUp(self):
        self.client = TestClient()
        self.client_obj1 = Client.objects.create(
            name="John Doe",
            email="john@example.com",
            address="123 Main St"
        )
        self.client_obj2 = Client.objects.create(
            name="Jane Smith",
            email="jane@example.com",
            address="456 Oak Ave"
        )
        self.invoice1 = Invoice.objects.create(
            client=self.client_obj1,
            invoice_number="INV-001",
            date=date.today(),
            due_date=date.today() + timedelta(days=30),
            status="draft"
        )
        self.invoice2 = Invoice.objects.create(
            client=self.client_obj2,
            invoice_number="INV-002",
            date=date.today(),
            due_date=date.today() + timedelta(days=30),
            status="sent"
        )
    
    def test_invoice_search_by_number(self):
        """Test invoice search by invoice number."""
        response = self.client.get(reverse('invoices:invoice_list'), {'search': 'INV-001'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.invoice1.invoice_number)
        self.assertNotContains(response, self.invoice2.invoice_number)
    
    def test_invoice_search_by_client_name(self):
        """Test invoice search by client name."""
        response = self.client.get(reverse('invoices:invoice_list'), {'search': 'John'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.invoice1.invoice_number)
        self.assertNotContains(response, self.invoice2.invoice_number)
    
    def test_invoice_search_by_client_email(self):
        """Test invoice search by client email."""
        response = self.client.get(reverse('invoices:invoice_list'), {'search': 'jane@example.com'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.invoice2.invoice_number)
        self.assertNotContains(response, self.invoice1.invoice_number)
    
    def test_invoice_filter_by_status(self):
        """Test invoice filter by status."""
        response = self.client.get(reverse('invoices:invoice_list'), {'status': 'draft'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.invoice1.invoice_number)
        self.assertNotContains(response, self.invoice2.invoice_number)
    
    def test_invoice_filter_by_date_range(self):
        """Test invoice filter by date range."""
        yesterday = date.today() - timedelta(days=1)
        tomorrow = date.today() + timedelta(days=1)
        
        response = self.client.get(reverse('invoices:invoice_list'), {
            'date_from': yesterday,
            'date_to': tomorrow
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.invoice1.invoice_number)
        self.assertContains(response, self.invoice2.invoice_number)


class ClientSearchTest(TestCase):
    """Test cases for client search functionality."""
    
    def setUp(self):
        self.client = TestClient()
        self.client_obj1 = Client.objects.create(
            name="John Doe",
            email="john@example.com",
            phone="123-456-7890",
            address="123 Main St"
        )
        self.client_obj2 = Client.objects.create(
            name="Jane Smith",
            email="jane@example.com",
            phone="987-654-3210",
            address="456 Oak Ave"
        )
    
    def test_client_search_by_name(self):
        """Test client search by name."""
        response = self.client.get(reverse('invoices:client_list'), {'search': 'John'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.client_obj1.name)
        self.assertNotContains(response, self.client_obj2.name)
    
    def test_client_search_by_email(self):
        """Test client search by email."""
        response = self.client.get(reverse('invoices:client_list'), {'search': 'jane@example.com'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.client_obj2.name)
        self.assertNotContains(response, self.client_obj1.name)
    
    def test_client_search_by_phone(self):
        """Test client search by phone."""
        response = self.client.get(reverse('invoices:client_list'), {'search': '123-456'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.client_obj1.name)
        self.assertNotContains(response, self.client_obj2.name)


class PDFGenerationTest(TestCase):
    """Test cases for PDF generation."""
    
    def setUp(self):
        self.client = TestClient()
        self.client_obj = Client.objects.create(
            name="John Doe",
            email="john@example.com",
            address="123 Main St, City, State 12345"
        )
        self.invoice = Invoice.objects.create(
            client=self.client_obj,
            invoice_number="INV-001",
            date=date.today(),
            due_date=date.today() + timedelta(days=30),
            status="draft"
        )
        # Add invoice items
        InvoiceItem.objects.create(
            invoice=self.invoice,
            description="Test Item 1",
            quantity=Decimal('2.00'),
            unit_price=Decimal('10.00')
        )
        InvoiceItem.objects.create(
            invoice=self.invoice,
            description="Test Item 2",
            quantity=Decimal('1.00'),
            unit_price=Decimal('15.00')
        )
    
    def test_pdf_generation_contains_invoice_data(self):
        """Test that PDF contains invoice data."""
        # Create a user and login to avoid authentication issues
        user, created = User.objects.get_or_create(username='testuser', defaults={'password': 'testpass123'})
        self.client.force_login(user)
        
        response = self.client.get(reverse('invoices:invoice_pdf', args=[self.invoice.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        
        # Check that PDF filename is correct
        expected_filename = f"invoice_{self.invoice.invoice_number}.pdf"
        self.assertIn(expected_filename, response['Content-Disposition'])
    
    def test_public_pdf_generation_with_token(self):
        """Test public PDF generation with secure token."""
        # Test with token parameter
        response = self.client.get(reverse('invoices:invoice_pdf', args=[self.invoice.pk]) + f'?token={self.invoice.secure_token}')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
    
    def test_public_pdf_generation_with_invalid_token(self):
        """Test public PDF generation with invalid token."""
        invalid_token = "00000000-0000-0000-0000-000000000000"  # Valid UUID format but non-existent
        response = self.client.get(reverse('invoices:invoice_public_pdf', args=[invalid_token]))
        self.assertEqual(response.status_code, 404)