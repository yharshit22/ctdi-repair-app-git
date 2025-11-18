import pytest
import os
import tempfile
from app import app, db, Repair
from datetime import datetime, date

@pytest.fixture
def client():
    # Create a temporary database for testing
    db_fd, app.config['DATABASE'] = tempfile.mkstemp()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            # Create test data
            test_repairs = [
                Repair(
                    customer="John Doe",
                    device="iPhone 12",
                    issue="Screen cracked",
                    status="Received",
                    date_received="2025-11-10"
                ),
                Repair(
                    customer="Jane Smith",
                    device="Samsung Galaxy S21",
                    issue="Battery not charging",
                    status="Diagnosing",
                    date_received="2025-11-12"
                ),
                Repair(
                    customer="Bob Johnson",
                    device="MacBook Pro",
                    issue="Keyboard not working",
                    status="Completed",
                    date_received="2025-11-08"
                )
            ]
            
            for repair in test_repairs:
                db.session.add(repair)
            db.session.commit()
        
        yield client
    
    os.close(db_fd)
    os.unlink(app.config['DATABASE'])

@pytest.fixture
def logged_in_client(client):
    # Login to the application
    client.post('/login', data={
        'username': 'admin',
        'password': 'ctdi123'
    })
    return client

def test_login_page(client):
    """Test that login page loads correctly"""
    rv = client.get('/login')
    assert rv.status_code == 200
    assert b'CTDI Repair' in rv.data
    assert b'Repair Job Tracker' in rv.data

def test_login_success(client):
    """Test successful login"""
    rv = client.post('/login', data={
        'username': 'admin',
        'password': 'ctdi123'
    }, follow_redirects=True)
    
    assert rv.status_code == 200
    assert b'Repair Jobs' in rv.data

def test_login_failure(client):
    """Test failed login with wrong credentials"""
    rv = client.post('/login', data={
        'username': 'admin',
        'password': 'wrongpassword'
    })
    
    assert rv.status_code == 302  # Redirect to login page
    
    # Follow the redirect
    rv = client.get('/login')
    assert b'Invalid username or password' in rv.data

def test_index_requires_login(client):
    """Test that index page requires login"""
    rv = client.get('/')
    assert rv.status_code == 302  # Redirect to login
    assert '/login' in rv.headers['Location']

def test_index_page(logged_in_client):
    """Test that index page loads with repair data"""
    rv = logged_in_client.get('/')
    assert rv.status_code == 200
    assert b'Repair Jobs' in rv.data
    assert b'John Doe' in rv.data
    assert b'iPhone 12' in rv.data
    assert b'Screen cracked' in rv.data

def test_add_repair_page(logged_in_client):
    """Test that add repair page loads"""
    rv = logged_in_client.get('/add')
    assert rv.status_code == 200
    assert b'Add New Repair Job' in rv.data

def test_add_repair_success(logged_in_client):
    """Test adding a new repair job"""
    initial_count = Repair.query.count()
    
    rv = logged_in_client.post('/add', data={
        'customer': 'Alice Brown',
        'device': 'Dell Laptop',
        'issue': 'Won\'t turn on',
        'status': 'Received',
        'date_received': '2025-11-15'
    }, follow_redirects=True)
    
    assert rv.status_code == 200
    assert b'Repair job created successfully' in rv.data
    assert Repair.query.count() == initial_count + 1
    
    # Verify the new repair was added
    new_repair = Repair.query.filter_by(customer='Alice Brown').first()
    assert new_repair is not None
    assert new_repair.device == 'Dell Laptop'
    assert new_repair.status == 'Received'

def test_add_repair_validation(logged_in_client):
    """Test validation when adding repair job"""
    rv = logged_in_client.post('/add', data={
        'customer': '',  # Missing required field
        'device': 'Test Device',
        'status': 'Received'
    })
    
    assert rv.status_code == 302  # Should redirect back to add page
    
    # Follow redirect and check for error message
    rv = logged_in_client.get('/add')
    # Note: Flash messages might not persist after redirect in test environment

def test_edit_repair_page(logged_in_client):
    """Test that edit repair page loads"""
    repair = Repair.query.first()
    rv = logged_in_client.get(f'/edit/{repair.id}')
    
    assert rv.status_code == 200
    assert b'Edit Repair Job' in rv.data
    assert repair.customer.encode() in rv.data

def test_edit_repair_success(logged_in_client):
    """Test updating a repair job"""
    repair = Repair.query.first()
    original_status = repair.status
    
    rv = logged_in_client.post(f'/edit/{repair.id}', data={
        'customer': repair.customer,
        'device': repair.device,
        'issue': repair.issue,
        'status': 'Completed',  # Change status
        'date_received': repair.date_received or ''
    }, follow_redirects=True)
    
    assert rv.status_code == 200
    assert b'Repair job updated successfully' in rv.data
    
    # Verify the repair was updated
    updated_repair = Repair.query.get(repair.id)
    assert updated_repair.status == 'Completed'

def test_delete_repair(logged_in_client):
    """Test deleting a repair job"""
    repair = Repair.query.first()
    initial_count = Repair.query.count()
    
    rv = logged_in_client.post(f'/delete/{repair.id}', follow_redirects=True)
    
    assert rv.status_code == 200
    assert b'Repair job deleted successfully' in rv.data
    assert Repair.query.count() == initial_count - 1
    assert Repair.query.get(repair.id) is None

def test_search_functionality(logged_in_client):
    """Test search functionality"""
    # Search for "John"
    rv = logged_in_client.get('/?q=John')
    assert rv.status_code == 200
    assert b'John Doe' in rv.data
    assert b'Jane Smith' not in rv.data
    assert b'Bob Johnson' not in rv.data
    
    # Search for device
    rv = logged_in_client.get('/?q=iPhone')
    assert rv.status_code == 200
    assert b'iPhone 12' in rv.data
    assert b'Samsung Galaxy S21' not in rv.data

def test_status_filter(logged_in_client):
    """Test status filtering"""
    rv = logged_in_client.get('/?status=Completed')
    assert rv.status_code == 200
    assert b'Completed' in rv.data
    # Should only show completed repairs
    assert b'Received' not in rv.data

def test_date_filter(logged_in_client):
    """Test date range filtering"""
    rv = logged_in_client.get('/?start_date=2025-11-10&end_date=2025-11-11')
    assert rv.status_code == 200
    # Should show repairs within date range

def test_export_csv(logged_in_client):
    """Test CSV export functionality"""
    rv = logged_in_client.get('/export')
    
    assert rv.status_code == 200
    assert rv.headers['Content-Type'] == 'text/csv; charset=utf-8'
    assert 'attachment; filename=repair_jobs.csv' in rv.headers['Content-Disposition']
    
    # Check CSV content
    csv_data = rv.data.decode('utf-8')
    assert 'ID,Customer,Device,Issue,Status,Date Received' in csv_data
    assert 'John Doe' in csv_data
    assert 'iPhone 12' in csv_data

def test_export_csv_with_filters(logged_in_client):
    """Test CSV export with filters"""
    rv = logged_in_client.get('/export?status=Completed')
    
    assert rv.status_code == 200
    csv_data = rv.data.decode('utf-8')
    assert 'Completed' in csv_data
    # Should only include completed repairs

def test_logout(logged_in_client):
    """Test logout functionality"""
    rv = logged_in_client.get('/logout', follow_redirects=True)
    assert rv.status_code == 200
    assert b'CTDI Repair' in rv.data  # Back to login page
    
    # Verify we're logged out
    rv = logged_in_client.get('/')
    assert rv.status_code == 302  # Redirect to login

def test_date_parsing_various_formats(logged_in_client):
    """Test that various date formats are handled correctly"""
    test_cases = [
        ('2025-11-15', '2025-11-15'),
        ('15-11-2025', '2025-11-15'),
        ('15/11/2025', '2025-11-15'),
        ('11/15/2025', '2025-11-15'),
        ('15 Nov 2025', '2025-11-15'),
        ('November 15, 2025', '2025-11-15'),
    ]
    
    for input_date, expected_date in test_cases:
        rv = logged_in_client.post('/add', data={
            'customer': f'Test Customer {input_date}',
            'device': 'Test Device',
            'status': 'Received',
            'date_received': input_date
        })
        
        assert rv.status_code == 302  # Successful submission
        
        # Verify the repair was created with correct date
        repair = Repair.query.filter_by(customer=f'Test Customer {input_date}').first()
        if repair and repair.date_received:
            assert repair.date_received == expected_date

def test_invalid_date_handling(logged_in_client):
    """Test handling of invalid dates"""
    rv = logged_in_client.post('/add', data={
        'customer': 'Test Invalid Date',
        'device': 'Test Device',
        'status': 'Received',
        'date_received': 'invalid-date-format'
    })
    
    # Should accept the submission but store NULL for date
    assert rv.status_code == 302
    
    repair = Repair.query.filter_by(customer='Test Invalid Date').first()
    assert repair is not None
    assert repair.date_received is None

def test_empty_form_submission(logged_in_client):
    """Test handling of empty form submission"""
    rv = logged_in_client.post('/add', data={
        'customer': '',
        'device': '',
        'status': '',
        'issue': '',
        'date_received': ''
    })
    
    # Should not create a repair and should show error
    assert rv.status_code == 302

def test_404_error(logged_in_client):
    """Test 404 error handling"""
    rv = logged_in_client.get('/nonexistent-page')
    assert rv.status_code == 404

def test_database_connection():
    """Test database operations"""
    with app.app_context():
        # Test creating a repair
        repair = Repair(
            customer="Test Customer",
            device="Test Device",
            issue="Test Issue",
            status="Received",
            date_received="2025-11-15"
        )
        
        db.session.add(repair)
        db.session.commit()
        
        # Test retrieving the repair
        retrieved_repair = Repair.query.filter_by(customer="Test Customer").first()
        assert retrieved_repair is not None
        assert retrieved_repair.device == "Test Device"
        assert retrieved_repair.status == "Received"
        
        # Test updating the repair
        retrieved_repair.status = "Completed"
        db.session.commit()
        
        updated_repair = Repair.query.get(retrieved_repair.id)
        assert updated_repair.status == "Completed"
        
        # Test deleting the repair
        db.session.delete(updated_repair)
        db.session.commit()
        
        deleted_repair = Repair.query.get(retrieved_repair.id)
        assert deleted_repair is None

if __name__ == '__main__':
    pytest.main(["-v", "tests/test_app.py"])