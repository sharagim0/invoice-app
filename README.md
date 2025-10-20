# Invoice Management System

A comprehensive Django-based invoice management system with PDF generation capabilities, built with modern web technologies and best practices.

## Features

### 🧾 Invoice Management
- **Create, edit, and delete invoices** with a user-friendly web interface
- **Invoice items management** with automatic total calculation
- **Multiple invoice statuses**: Draft, Sent, Paid, Overdue, Cancelled
- **Invoice numbering** with customizable format
- **Due date tracking** with automatic overdue detection

### 👥 Client Management
- **Complete client profiles** with contact information
- **Client-invoice relationships** for easy tracking
- **Search and filter** clients by name, email, or phone
- **Client history** showing all associated invoices

### 📄 PDF Generation
- **Professional PDF invoices** using WeasyPrint
- **Public access links** with secure tokens for sharing
- **Responsive design** optimized for printing
- **Customizable templates** with company branding

### 🔍 Search & Filter
- **Advanced search** across invoices and clients
- **Filter by status, date range**, and other criteria
- **Pagination** for large datasets
- **Real-time search** with instant results

### 🔐 Authentication & Security
- **Django admin integration** for user management
- **Role-based access control** (admin vs public)
- **Secure token system** for public PDF access
- **CSRF protection** and input validation

## Technology Stack

- **Backend**: Django 5.2.7
- **Database**: SQLite (development), PostgreSQL (production ready)
- **PDF Generation**: WeasyPrint
- **Frontend**: Bootstrap 5, HTML5, CSS3, JavaScript
- **Icons**: Font Awesome 6
- **Testing**: Django TestCase, pytest

## Installation

### Prerequisites

- Python 3.8+
- pip (Python package manager)
- Git

### 1. Clone the Repository

```bash
git clone <repository-url>
cd invoice_app
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install django weasyprint pillow reportlab
```

### 4. Database Setup

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create Superuser

```bash
python manage.py createsuperuser
```

### 6. Create Sample Data (Optional)

```bash
python create_sample_data.py
```

### 7. Run Development Server

```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000` to access the application.

## Usage

### Admin Interface

1. **Login**: Visit `/admin/` and use your superuser credentials
2. **Manage Data**: Create, edit, and delete clients, invoices, and invoice items
3. **Bulk Operations**: Use Django admin's built-in bulk actions

### Public Interface

1. **View Invoices**: Browse all invoices with search and filter options
2. **View Clients**: Manage client information
3. **PDF Generation**: Download invoices as PDF files
4. **Public Access**: Share invoice PDFs using secure tokens

### Creating an Invoice

1. **Add Client**: First, create a client in the admin or via the web interface
2. **Create Invoice**: Fill in invoice details (number, dates, status)
3. **Add Items**: Specify description, quantity, and unit price for each item
4. **Save**: The system automatically calculates totals
5. **Generate PDF**: Download or share the invoice as a PDF

### PDF Sharing

Each invoice has a unique secure token that allows public access to the PDF:

```
https://yourdomain.com/pdf/<secure-token>/
```

This allows you to share invoices with clients without requiring them to log in.

## API Endpoints

### Invoice Endpoints
- `GET /` - Invoice list with search/filter
- `GET /create/` - Create new invoice (requires login)
- `GET /<id>/` - Invoice detail view
- `GET /<id>/edit/` - Edit invoice (requires login)
- `GET /<id>/delete/` - Delete invoice (requires login)
- `GET /<id>/pdf/` - Download invoice PDF
- `GET /pdf/<token>/` - Public PDF access

### Client Endpoints
- `GET /clients/` - Client list with search
- `GET /clients/create/` - Create new client (requires login)
- `GET /clients/<id>/` - Client detail view
- `GET /clients/<id>/edit/` - Edit client (requires login)

## Testing

Run the test suite:

```bash
python manage.py test
```

The test suite includes:
- **Model tests**: Client, Invoice, and InvoiceItem model functionality
- **Form tests**: Form validation and data handling
- **View tests**: All view endpoints and authentication
- **Search tests**: Search and filter functionality
- **PDF tests**: PDF generation and public access

## Configuration

### Environment Variables

Create a `.env` file for production settings:

```env
DEBUG=False
SECRET_KEY=your-secret-key
DATABASE_URL=postgresql://user:password@localhost/dbname
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
```

### Database Configuration

For production, update `settings.py` to use PostgreSQL:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'invoice_db',
        'USER': 'your_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### Static Files

For production, collect static files:

```bash
python manage.py collectstatic
```

## Deployment

### Using Docker

1. **Create Dockerfile**:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
RUN python manage.py collectstatic --noinput
CMD ["gunicorn", "invoice_app.wsgi:application"]
```

2. **Build and run**:
```bash
docker build -t invoice-app .
docker run -p 8000:8000 invoice-app
```

### Using Heroku

1. **Install Heroku CLI**
2. **Create Procfile**:
```
web: gunicorn invoice_app.wsgi:application
```

3. **Deploy**:
```bash
heroku create your-app-name
git push heroku main
heroku run python manage.py migrate
heroku run python manage.py createsuperuser
```

## Customization

### Styling

- **Templates**: Modify templates in `invoices/templates/invoices/`
- **CSS**: Add custom styles to `base.html`
- **Bootstrap**: The app uses Bootstrap 5 for responsive design

### PDF Templates

- **Template**: Edit `invoice_pdf.html` for PDF layout
- **Styling**: Modify CSS in the PDF template
- **Company Info**: Update company details in the PDF template

### Models

- **Add Fields**: Extend models in `invoices/models.py`
- **Validation**: Add custom validation methods
- **Relationships**: Create additional model relationships

## Troubleshooting

### Common Issues

1. **WeasyPrint Installation**:
   ```bash
   # On Ubuntu/Debian
   sudo apt-get install libcairo2-dev libpango1.0-dev libgdk-pixbuf2.0-dev libffi-dev shared-mime-info
   
   # On macOS
   brew install cairo pango gdk-pixbuf libffi
   ```

2. **Permission Errors**:
   ```bash
   chmod +x create_sample_data.py
   ```

3. **Database Issues**:
   ```bash
   python manage.py migrate --run-syncdb
   ```

### Debug Mode

Enable debug mode in `settings.py`:
```python
DEBUG = True
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue in the repository
- Check the documentation
- Review the test cases for usage examples

## Changelog

### Version 1.0.0
- Initial release
- Complete invoice management system
- PDF generation with WeasyPrint
- Client management
- Search and filter functionality
- Admin interface integration
- Comprehensive test suite
- Sample data creation script

---

**Built with ❤️ using Django and modern web technologies**

