# Ticket Management System

This is a Django-based Ticket Management System.

## Setup Instructions

Follow these steps to set up and run the project locally:

### 1. Clone the repository

```bash
git clone <repository_url>
cd "tickets/ticket management"
```
Replace `<repository_url>` with the actual URL of your repository.

### 2. Create a virtual environment and install dependencies

It is recommended to use a virtual environment to manage project dependencies.

```bash
python -m venv venv
.\venv\Scripts\activate  # On Windows
# source venv/bin/activate  # On macOS/Linux
pip install -r requirements.txt
```

### 3. Database Configuration

This project uses SQL Server. Ensure you have SQL Server installed and configured.

**Database Name:** `ticket_management`
**Host:** `DESKTOP-53P03TO\SQLEXPRESS` (This is configured in `config/settings.py`)

**Note on Remote Database Access:**
If you intend for others to connect to your SQL Server instance from their machines, you will need to:
1.  **Configure SQL Server for remote connections:** Ensure SQL Server is configured to allow remote connections (e.g., enable TCP/IP in SQL Server Configuration Manager).
2. Download: https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
3. run ....'pip install pyodbc mssql-django'


2.  **Open Firewall Ports:** Open the SQL Server port (default 1433) in your machine's firewall.
3.  **Use Hostname/IP:** Other users will need to update the `HOST` setting in their `config/settings.py` to your machine's hostname or IP address (e.g., `HOST': 'YOUR_MACHINE_IP_OR_HOSTNAME\\SQLEXPRESS'`).

You might need to install the ODBC Driver for SQL Server if you haven't already. For Windows, you can download it from Microsoft's website.

### 4. Apply Migrations

Once the database is set up, apply the Django migrations to create the necessary tables:

```bash
python manage.py migrate
```

### 5. Create a Superuser (Optional)

To access the Django admin panel, create a superuser:

```bash
python manage.py createsuperuser
```
Follow the prompts to create your superuser account.

### 6. Run the Development Server

```bash
python manage.py runserver
```

The application will be accessible at `http://127.0.0.1:8000/`.

### 7. Accessing the Portals

- **Admin Portal:** `http://127.0.0.1:8000/adminportal/`
- **Employee Portal:** `http://127.0.0.1:8000/employeeportal/`
- **Login Page:** `http://127.0.0.1:8000/` (This is the default login page for both portals)
- **Django-admin:** `http://127.0.0.1:8000/Django-Admin/`

## Project Structure Overview

- `adminportal/`: Contains modules related to the admin functionalities.
- `employeeportal/`: Contains modules related to the employee functionalities.
- `core/`: Contains core functionalities, user models, and common utilities.
- `config/`: Project settings and URL configurations.
- `manage.py`: Django's command-line utility for administrative tasks.
- `requirements.txt`: Lists all Python dependencies.
