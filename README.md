# CTDI Repair - Repair Job Tracker

A complete, production-ready web application for managing repair jobs with a clean, modern interface and robust backend functionality.

## Features

- ✅ **Full CRUD Operations** - Create, Read, Update, Delete repair jobs
- ✅ **Advanced Search & Filtering** - Multi-field search with status and date filters
- ✅ **CSV Export** - Export filtered results to CSV format
- ✅ **Light/Dark Theme** - Toggle between themes with persistent preference
- ✅ **Responsive Design** - Works perfectly on desktop and mobile devices
- ✅ **Date Normalization** - Handles multiple date formats automatically
- ✅ **Authentication** - Secure login system with session management
- ✅ **Comprehensive Testing** - Full test suite included
- ✅ **Error Handling** - Graceful error pages with detailed logging

## Technology Stack

- **Backend**: Flask + Flask-SQLAlchemy
- **Database**: SQLite (repairs.db)
- **Frontend**: Server-rendered Jinja2 templates
- **Styling**: Modern CSS with CSS custom properties
- **JavaScript**: Vanilla JS with theme persistence
- **Testing**: pytest with Flask test client

## Quick Start

### 1. Setup Virtual Environment

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Initialize Database

```bash
# Create repairs table (safe to run multiple times)
python create_repairs_table.py

# Optional: Seed with sample data
python seed_data.py

# Optional: Normalize date formats
python fix_dates.py
```

### 4. Run the Application

```bash
# Option 1: Direct run
python app.py

# Option 2: Using Flask command
flask run

# Option 3: With custom host/port
python app.py --host=0.0.0.0 --port=8080
```

### 5. Access the Application

- Open your browser and navigate to: `http://localhost:5000`
- Login with credentials: `admin` / `ctdi123`
- Start managing your repair jobs!

## Default Login Credentials

- **Username**: `admin`
- **Password**: `ctdi123`

## Project Structure

```
CTDI Repair/
├── app.py                      # Main Flask application
├── create_repairs_table.py     # Database initialization script
├── fix_dates.py               # Date normalization script
├── seed_data.py               # Sample data insertion script
├── requirements.txt           # Python dependencies
├── repairs.db                 # SQLite database (created automatically)
├── error.log                  # Error log file (created automatically)
├── templates/                 # HTML templates
│   ├── index.html            # Main dashboard with repair list
│   ├── add.html              # Add new repair form
│   ├── edit.html             # Edit repair form
│   ├── login.html            # Login page
│   └── error.html            # Error page template
├── static/                    # Static assets
│   ├── css/
│   │   └── main.css          # Main stylesheet
│   └── js/
│       └── main.js           # JavaScript functionality
└── tests/
    └── test_app.py           # Test suite
```

## Data Model

The application uses a single `repairs` table with the following structure:

```sql
repairs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer TEXT,
    device TEXT,
    issue TEXT,
    status TEXT,          -- Allowed values: Received, Diagnosing, Repairing, Completed, Delivered
    date_received TEXT    -- ISO date string 'YYYY-MM-DD' or NULL
)
```

## Available Routes

### Authentication Routes
- `GET /login` - Show login form
- `POST /login` - Process login
- `GET /logout` - Logout user

### Main Application Routes
- `GET /` - List repairs with filters and statistics
- `GET /add` - Show add repair form
- `POST /add` - Create new repair record
- `GET /edit/<id>` - Show edit form for repair
- `POST /edit/<id>` - Update repair record
- `POST /delete/<id>` - Delete repair record
- `GET /export` - Export repairs to CSV

## Features in Detail

### Search & Filtering
- **Multi-field search**: Searches across customer, device, and issue fields
- **Status filtering**: Filter by repair status
- **Date range filtering**: Filter by date received
- **Combined filters**: Use multiple filters simultaneously

### Date Handling
- **Multiple format support**: Accepts various date formats (YYYY-MM-DD, DD-MM-YYYY, DD/MM/YYYY, etc.)
- **Automatic normalization**: Converts all dates to ISO format (YYYY-MM-DD)
- **Future date prevention**: Validates that dates are not in the future
- **Graceful fallback**: Unparseable dates are stored as NULL with logging

### CSV Export
- **Filtered export**: Exports only currently filtered results
- **Proper formatting**: UTF-8 encoded with proper CSV quoting
- **Headers included**: Column headers in the first row
- **Download trigger**: Browser automatically downloads the file

### Theme System
- **Light/Dark toggle**: User can switch between themes
- **Persistent preference**: Theme choice saved in localStorage
- **Smooth transitions**: Animated theme switching
- **System detection**: Respects user's system theme preference

### Error Handling
- **Comprehensive logging**: All errors logged to error.log
- **User-friendly messages**: Clear error messages for users
- **Detailed error pages**: Informative 404 and 500 error pages
- **Graceful degradation**: Application continues to function despite errors

## Testing

Run the comprehensive test suite:

```bash
# Run all tests
pytest tests/test_app.py -v

# Run with coverage
pytest tests/test_app.py --cov=app

# Run specific test
pytest tests/test_app.py::test_login_success -v
```

Tests cover:
- Authentication (login/logout)
- CRUD operations (create, read, update, delete)
- Search and filtering functionality
- CSV export
- Date parsing and validation
- Error handling
- Database operations

## Maintenance Scripts

### Date Normalization
```bash
python fix_dates.py
```
- Scans all date fields in the database
- Attempts to parse various date formats
- Converts parseable dates to ISO format (YYYY-MM-DD)
- Sets unparseable dates to NULL
- Creates automatic backup before changes

### Database Initialization
```bash
python create_repairs_table.py
```
- Creates repairs table if it doesn't exist
- Safe to run multiple times
- Shows current database statistics

### Sample Data
```bash
python seed_data.py
```
- Adds sample repair jobs with various statuses
- Includes different date formats for testing
- Demonstrates all features of the application

## Browser Compatibility

- ✅ Chrome 90+
- ✅ Firefox 88+
- ✅ Safari 14+
- ✅ Edge 90+
- ✅ Mobile browsers (iOS Safari, Chrome Mobile)

## Performance

- **Fast loading**: Optimized CSS and JavaScript
- **Efficient queries**: Indexed database queries
- **Responsive images**: Optimized for different screen sizes
- **Minimal dependencies**: Only essential packages included

## Security Features

- **Session-based authentication**: Secure session management
- **CSRF protection**: Built into Flask forms
- **Input validation**: Server-side validation for all inputs
- **SQL injection prevention**: Using SQLAlchemy ORM
- **XSS protection**: Proper HTML escaping in templates

## Customization

### Styling
- Modify `static/css/main.css` for custom styling
- CSS custom properties allow easy theme customization
- Responsive breakpoints can be adjusted

### Functionality
- Extend the `Repair` model in `app.py` for additional fields
- Add new routes following the existing patterns
- Modify form validation in the route handlers

### Database
- Switch to PostgreSQL or MySQL by changing the SQLALCHEMY_DATABASE_URI
- Add database migrations using Flask-Migrate
- Create additional tables as needed

## Troubleshooting

### Common Issues

1. **Database locked error**
   - Close any open database connections
   - Restart the Flask application

2. **Port already in use**
   - Change the port: `python app.py --port=8080`
   - Kill the process using the port

3. **Template not found error**
   - Ensure templates directory exists
   - Check template file names and paths

4. **CSS/JS not loading**
   - Verify static files are in the correct directory
   - Check file permissions

### Debug Mode

Enable debug mode for detailed error messages:

```python
# In app.py, change:
app.run(debug=True)
```

## Production Deployment

### Using Gunicorn
```bash
pip install gunicorn
gunicorn app:app -b 0.0.0.0:5000
```

### Using uWSGI
```bash
pip install uwsgi
uwsgi --http :5000 --wsgi-file app.py --callable app
```

### Environment Variables
```bash
export FLASK_ENV=production
export FLASK_SECRET_KEY=your-secret-key-here
```

## License

This project is provided as-is for educational and commercial use.

## Support

For issues, feature requests, or questions:
1. Check the troubleshooting section
2. Review the test cases for usage examples
3. Check the error.log file for detailed error information

---

**Built with ❤️ for the repair community**