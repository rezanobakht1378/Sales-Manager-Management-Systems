# Sales Manager — سامانه مدیریت فروش

A modern Persian desktop application for managing sales units, employees, orders, sales targets, and performance analytics.

Built with **Python, PySide6, SQLite, and Cryptography**, featuring a Persian RTL interface, encrypted order images, interactive dashboards, and Excel/PDF report generation.

---

## ✨ Features

### 1. Authentication & Security
- Single-administrator authentication.
- Secure password hashing using PBKDF2-HMAC-SHA256 with random salt.
- Change administrator password from the application.
- Encrypted image storage using Fernet (AES-based authenticated encryption).
- Separate encryption key storage.
- Configurable application settings through environment variables.

### 2. Sales Unit Management
- Create and manage sales units.
- Assign employees to sales units.
- View unit and employee information.
- Prevent deletion of units that contain employees.

### 3. Employee Management
- Register employees.
- Assign employees to sales units.
- Activate or deactivate employees.
- View individual employee sales performance.
- Track order counts and target achievement.

### 4. Order Management
Each order contains:

| Field | Description |
|---|---|
| ID | Unique order identifier |
| Employee | Employee responsible for the sale |
| Date | Order registration date |
| Price | Sales amount in Iranian Toman |
| Target | Automatically calculated target |
| Image | Encrypted order image |
| Created At | Record creation timestamp |

Features:
- Register new orders.
- Upload order images.
- Automatically calculate sales targets.
- View registered orders.
- Display decrypted order images.
- Delete orders.

### 5. Sales Dashboard

Interactive dashboard with four reporting periods:

- Daily
- Weekly
- Monthly
- Yearly

Dashboard metrics:

- Total sales revenue.
- Total number of orders.
- Total sales targets.
- Target achievement percentage.
- Employee sales ranking.
- Sales performance charts.

### 6. Reporting & Export

Generate reports for a selected date range.

**Excel (.xlsx)**
- Employee performance summary.
- Sales revenue.
- Order counts.
- Target achievement.
- Detailed order records.

**PDF (.pdf)**
- Employee performance report.
- Sales and target summaries.
- Persian text support using the bundled Vazirmatn font.

---

## 🛠 Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.11+ |
| Desktop GUI | PySide6 |
| Database | SQLite |
| Database Access | SQLite3 |
| Password Security | PBKDF2-HMAC-SHA256 |
| Image Encryption | Cryptography / Fernet |
| Data Visualization | Matplotlib |
| Excel Export | OpenPyXL |
| PDF Export | ReportLab |
| Persian Date Support | jdatetime |
| Persian Text Rendering | arabic-reshaper / python-bidi |
| Configuration | python-dotenv |

---

## 📁 Project Structure

```text
sales_desktop_fa/
│
├── main.py
├── requirements.txt
├── README.md
├── .env.example
├── assets/
│   └── Vazirmatn-Regular.ttf
│
└── sales_app/
    ├── __init__.py
    ├── config.py
    ├── db.py
    ├── security.py
    ├── services.py
    └── ui.py
```

### Main Modules

| File | Responsibility |
|---|---|
| `main.py` | Application entry point |
| `config.py` | Environment variables and application paths |
| `db.py` | SQLite database and CRUD operations |
| `security.py` | Authentication utilities and image encryption |
| `services.py` | Target calculations, analytics, and report exports |
| `ui.py` | Desktop interface and application workflows |

---

## 🚀 Installation

### Requirements

- Windows 10/11 or another supported desktop operating system.
- Python 3.11 or newer.
- pip package manager.

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd sales_desktop_fa
```

### 2. Create a virtual environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example configuration:

Windows:

```bash
copy .env.example .env
```

Linux/macOS:

```bash
cp .env.example .env
```

Edit `.env`:

```env
APP_NAME=SalesManager

# Optional custom storage directory
# DATA_DIR=

# Optional explicit database path
# DB_PATH=

# Optional encrypted image storage path
# IMAGE_DIR=

# Optional encryption key location
# ENCRYPTION_KEY_PATH=

# Initial administrator account
INITIAL_ADMIN_USERNAME=admin
INITIAL_ADMIN_PASSWORD=ChangeMe123!
```

**Important:** Initial administrator credentials are only used when the database is created for the first time. Changing these environment variables later does not automatically change an existing account.

Never commit `.env` or the encryption key to Git.

### 5. Run the application

```bash
python main.py
```

---

## 🔐 Authentication

Default initial credentials:

| Field | Value |
|---|---|
| Username | `admin` |
| Password | `ChangeMe123!` |

Change the default password immediately after your first login.

The application stores password hashes rather than plaintext passwords.

---

## 🗄 Database Architecture

The application uses SQLite as its local relational database.

### Entity Relationship Diagram

```mermaid
erDiagram
    USERS {
        int id PK
        string username
        string salt
        string password_hash
    }

    UNITS {
        int id PK
        string name
    }

    EMPLOYEES {
        int id PK
        string name
        int unit_id FK
        boolean active
    }

    ORDERS {
        int id PK
        int employee_id FK
        date order_date
        integer price
        integer target
        string image_path
        datetime created_at
    }

    UNITS ||--o{ EMPLOYEES : contains
    EMPLOYEES ||--o{ ORDERS : creates
```

### Sales Target Calculation

The current target calculation follows the requested business rules:

```python
def calculate_target(price: int) -> int:
    if price > 7_000_000:
        return 2 * int(price / 2)

    return int(price / 4)
```

Rules:

- Sales of up to 7 million Toman: 25% of the sales amount.
- Sales above 7 million Toman: twice the integer half of the sales amount.

**Note:** For integer Toman amounts, the second formula effectively equals the entire sales amount. The implementation is centralized in `services.py` so it can be modified easily.

---

## 🔒 Encrypted Image Storage

Order images are encrypted before being written to disk.

The storage hierarchy organizes images by application user, employee, and order.

```text
SalesManager/
│
├── sales.db
├── image.key
│
└── encrypted_images/
    │
    └── user_admin/
        │
        ├── employee_1/
        │   ├── order_1.enc
        │   └── order_2.enc
        │
        └── employee_2/
            ├── order_3.enc
            └── order_4.enc
```

### Encryption workflow

1. Select an order image.
2. Read the image file.
3. Encrypt its content using Fernet.
4. Save the encrypted file in the corresponding employee directory.
5. Store the encrypted image path in SQLite.
6. Decrypt the image only when authorized application functionality requests it.

### Security considerations

- Encryption keys are stored separately from the database.
- Images are not stored as plaintext.
- Passwords are hashed using PBKDF2.
- The encryption key must be included in secure backups if encrypted images need to be restored.

**Warning:** Losing the encryption key makes existing encrypted images unrecoverable. Keep a protected backup of the key.

---

## 📊 Dashboard & Analytics

The dashboard calculates metrics from registered orders.

### Main metrics

| Metric | Calculation |
|---|---|
| Total Sales | Sum of order prices |
| Order Count | Number of registered orders |
| Total Target | Sum of order targets |
| Target Achievement | Sales / Target × 100 |

Employee reports include:

- Employee name.
- Sales unit.
- Number of orders.
- Total sales.
- Total target.
- Target achievement percentage.

---

## 📤 Export Reports

### Excel

Export employee performance and detailed order records:

```text
گزارش-فروش.xlsx
```

Includes:
- Employee performance worksheet.
- Detailed orders worksheet.
- Sales and target totals.

### PDF

Export a printable performance report:

```text
گزارش-فروش.pdf
```

The application bundles Vazirmatn for consistent Persian text rendering in the interface and PDF reports.

---

## 📦 Build Windows Executable

Install PyInstaller:

```bash
pip install pyinstaller
```

Build the application:

```bash
pyinstaller --noconfirm --windowed \
    --name SalesManager \
    --collect-all PySide6 \
    --collect-all matplotlib \
    --add-data "assets;assets" \
    main.py
```
or
```bash
pyinstaller --noconfirm --clean --windowed --onedir --name SalesManager --collect-all PySide6 --collect-all matplotlib main.py
```

The executable distribution will be generated under:

```text
dist/
└── SalesManager/
```

The application data is stored separately from the executable, so updating the application does not normally remove the database.

For production packaging, test the generated executable on a clean Windows machine and ensure all required dependencies and resources are included.

---

## 💾 Application Data Location

Default Windows data directory:

```text
%LOCALAPPDATA%\SalesManager\
```

Expected contents:

```text
SalesManager/
├── sales.db
├── image.key
└── encrypted_images/
```

You can override the storage directory using `DATA_DIR` in `.env`.

---

## ⚠️ Current Limitations

- Designed for a single local administrator.
- No network-based multi-user synchronization.
- No automatic cloud backup.
- The current date picker uses Gregorian dates; full Shamsi calendar integration remains future work.
- Encryption key protection can be strengthened using Windows DPAPI or Credential Manager.
- PDF Persian rendering uses the bundled Vazirmatn font.
- Full end-to-end testing of the packaged Windows executable is still required.

---

## 🛣 Roadmap

Potential future improvements:

- [ ] Full Jalali/Shamsi calendar integration.
- [ ] Advanced employee profiles and image galleries.
- [ ] Edit and update existing orders.
- [ ] Employee-specific sales history.
- [ ] Advanced date and unit filtering.
- [ ] More dashboard visualizations.
- [ ] Configurable target calculation rules.
- [ ] Automated encrypted backups.
- [ ] Database restoration workflow.
- [ ] Windows installer and application icon.
- [ ] Improved Persian PDF typography and layout.

---

## 📄 License

Choose an appropriate license before distributing this project publicly.

---

**Developed with Python ❤️**

سامانه مدیریت فروش — مدیریت واحدها، کارکنان، سفارش‌ها و عملکرد فروش در یک محیط دسکتاپ فارسی.
