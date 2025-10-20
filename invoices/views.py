from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse, Http404
from django.template.loader import render_to_string
from django.utils import timezone
from weasyprint import HTML, CSS
from weasyprint.text.fonts import FontConfiguration
import io
from .models import Client, Invoice, InvoiceItem
from .forms import InvoiceForm, InvoiceItemFormSet, ClientForm


def invoice_list(request):
    """List all invoices with search and filter functionality."""
    invoices = Invoice.objects.select_related('client').all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        invoices = invoices.filter(
            Q(invoice_number__icontains=search_query) |
            Q(client__name__icontains=search_query) |
            Q(client__email__icontains=search_query)
        )
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        invoices = invoices.filter(status=status_filter)
    
    # Filter by date range
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    if date_from:
        invoices = invoices.filter(date__gte=date_from)
    if date_to:
        invoices = invoices.filter(date__lte=date_to)
    
    # Pagination
    paginator = Paginator(invoices, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,
        'date_from': date_from,
        'date_to': date_to,
        'status_choices': Invoice.STATUS_CHOICES,
    }
    
    return render(request, 'invoices/invoice_list.html', context)


@login_required
def invoice_create(request):
    """Create a new invoice."""
    if request.method == 'POST':
        form = InvoiceForm(request.POST)
        formset = InvoiceItemFormSet(request.POST)
        
        if form.is_valid() and formset.is_valid():
            invoice = form.save(commit=False)
            invoice.save()
            
            # Save invoice items
            for item_form in formset:
                if item_form.cleaned_data and not item_form.cleaned_data.get('DELETE', False):
                    item = item_form.save(commit=False)
                    item.invoice = invoice
                    item.save()
            
            messages.success(request, f'Invoice {invoice.invoice_number} created successfully!')
            return redirect('invoice_detail', pk=invoice.pk)
    else:
        form = InvoiceForm()
        formset = InvoiceItemFormSet()
    
    context = {
        'form': form,
        'formset': formset,
        'title': 'Create Invoice',
    }
    
    return render(request, 'invoices/invoice_form.html', context)


@login_required
def invoice_edit(request, pk):
    """Edit an existing invoice."""
    invoice = get_object_or_404(Invoice, pk=pk)
    
    if request.method == 'POST':
        form = InvoiceForm(request.POST, instance=invoice)
        formset = InvoiceItemFormSet(request.POST, instance=invoice)
        
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(request, f'Invoice {invoice.invoice_number} updated successfully!')
            return redirect('invoice_detail', pk=invoice.pk)
    else:
        form = InvoiceForm(instance=invoice)
        formset = InvoiceItemFormSet(instance=invoice)
    
    context = {
        'form': form,
        'formset': formset,
        'invoice': invoice,
        'title': f'Edit Invoice {invoice.invoice_number}',
    }
    
    return render(request, 'invoices/invoice_form.html', context)


def invoice_detail(request, pk):
    """Display invoice details."""
    invoice = get_object_or_404(Invoice, pk=pk)
    context = {
        'invoice': invoice,
    }
    return render(request, 'invoices/invoice_detail.html', context)


def invoice_pdf(request, pk):
    """Generate PDF for invoice."""
    invoice = get_object_or_404(Invoice, pk=pk)
    
    # Check if user is authenticated or has secure token
    if not hasattr(request, 'user') or not request.user.is_authenticated:
        token = request.GET.get('token')
        if not token or str(invoice.secure_token) != token:
            raise Http404("Invoice not found")
    
    # Render HTML template
    html_string = render_to_string('invoices/invoice_pdf.html', {'invoice': invoice})
    
    # Generate PDF
    font_config = FontConfiguration()
    html = HTML(string=html_string)
    css = CSS(string='''
        @page {
            size: A4;
            margin: 1cm;
        }
        body {
            font-family: Arial, sans-serif;
            font-size: 12px;
            line-height: 1.4;
        }
        .header {
            border-bottom: 2px solid #333;
            margin-bottom: 20px;
            padding-bottom: 10px;
        }
        .invoice-info {
            float: right;
            text-align: right;
        }
        .client-info {
            margin-bottom: 20px;
        }
        .items-table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        .items-table th,
        .items-table td {
            border: 1px solid #ddd;
            padding: 8px;
            text-align: left;
        }
        .items-table th {
            background-color: #f2f2f2;
            font-weight: bold;
        }
        .total-section {
            margin-top: 20px;
            text-align: right;
        }
        .total-amount {
            font-size: 16px;
            font-weight: bold;
            border-top: 2px solid #333;
            padding-top: 5px;
        }
    ''', font_config=font_config)
    
    # Create PDF response
    pdf_file = html.write_pdf(stylesheets=[css], font_config=font_config)
    
    response = HttpResponse(pdf_file, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{invoice.invoice_number}.pdf"'
    
    return response


def invoice_public_pdf(request, token):
    """Generate PDF for invoice using secure token (public access)."""
    invoice = get_object_or_404(Invoice, secure_token=token)
    return invoice_pdf(request, invoice.pk)


@login_required
def invoice_delete(request, pk):
    """Delete an invoice."""
    invoice = get_object_or_404(Invoice, pk=pk)
    
    if request.method == 'POST':
        invoice_number = invoice.invoice_number
        invoice.delete()
        messages.success(request, f'Invoice {invoice_number} deleted successfully!')
        return redirect('invoice_list')
    
    context = {
        'invoice': invoice,
    }
    return render(request, 'invoices/invoice_confirm_delete.html', context)


def client_list(request):
    """List all clients with search functionality."""
    clients = Client.objects.all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        clients = clients.filter(
            Q(name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(clients, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
    }
    
    return render(request, 'invoices/client_list.html', context)


@login_required
def client_create(request):
    """Create a new client."""
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Client created successfully!')
            return redirect('client_list')
    else:
        form = ClientForm()
    
    context = {
        'form': form,
        'title': 'Create Client',
    }
    
    return render(request, 'invoices/client_form.html', context)


@login_required
def client_edit(request, pk):
    """Edit an existing client."""
    client = get_object_or_404(Client, pk=pk)
    
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            messages.success(request, 'Client updated successfully!')
            return redirect('client_list')
    else:
        form = ClientForm(instance=client)
    
    context = {
        'form': form,
        'client': client,
        'title': f'Edit Client {client.name}',
    }
    
    return render(request, 'invoices/client_form.html', context)


def client_detail(request, pk):
    """Display client details with their invoices."""
    client = get_object_or_404(Client, pk=pk)
    invoices = client.invoices.all().order_by('-date')
    
    # Calculate summary statistics
    paid_count = invoices.filter(status='paid').count()
    outstanding_count = invoices.exclude(status='paid').count()
    total_amount = sum(invoice.total for invoice in invoices)
    
    # Pagination for invoices
    paginator = Paginator(invoices, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'client': client,
        'page_obj': page_obj,
        'paid_count': paid_count,
        'outstanding_count': outstanding_count,
        'total_amount': total_amount,
    }
    
    return render(request, 'invoices/client_detail.html', context)