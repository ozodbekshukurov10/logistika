# LogiX — Premium Logistics Management Platform

LogiX is a world-class, production-ready, ultra-premium logistics management platform designed with luxury branding, immersive aesthetics, cinematic layouts, and enterprise-grade architecture. Inspired by high-end automotive websites and Apple-level UI/UX, LogiX provides full client, driver, and administrative portals, enabling seamless global shipping operations.

---

## 💎 Design Philosophy & Core Aesthetics
- **Dark Mode Luxury Theme**: Curated dark gray and absolute black backgrounds (#000000, #0b0b0b, #111111) paired with custom silver borders (#C0C0C0) and subtle animations.
- **Glassmorphism Panels**: UI cards built using modern backdrop filters (`blur(20px)`) and micro-glow highlights that feel alive on user interaction.
- **Sophisticated Typography**: Beautiful `Playfair Display` for bold elegant headings and `Inter` for crisp corporate readability.
- **Storytelling Layouts**: Immersive scrolling using GSAP ScrollTrigger, Parallax sections, statistics counters, and interactive global map interfaces.

---

## 🛠️ Technological Architecture
- **Framework**: Django 5.x+
- **Database**: PostgreSQL (configured with thread pooling and transactional security)
- **CSS Styling**: Vanilla CSS3 (curated custom properties, micro-animations, standard Bootstrap 5 grid layout only)
- **JavaScript & Libraries**:
  - **GSAP (GreenSock)**: Immersive ScrollTriggers, page reveals, and timelines
  - **Leaflet.js**: Interactively plotted shipping route maps with dark cartography layers
  - **Chart.js**: Financial revenues analysis, active orders, and status dashboards
  - **Bootstrap Icons**: Vector-based high-density icon packages

---

## 📁 Project Structure & Modular Applications
```text
logistics_platform/
├── apps/
│   ├── core/         # Activity logs, middleware, context processors, global views
│   ├── accounts/     # UserProfile, customer profiles, drivers profiles, saved addresses
│   ├── shipments/    # Vehicle, Warehouse, Order, Shipment, Payment tracking
│   ├── content/      # News articles, Team members, Testimonials, Achievements, Contacts
│   └── dashboard/    # Customer, Driver, and Admin Control panels
├── static/           # Global CSS, JS, and asset systems
│   ├── css/          # main.css, components.css, animations.css
│   └── js/           # main.js, calculator.js, dashboard.js, tracking.js
├── templates/        # Full responsive HTML5 templates
│   ├── partials/     # navbar.html, footer.html
│   ├── home/         # Homepage template
│   ├── about/        # About Company template
│   ├── services/     # Specialized service lines
│   ├── tracking/     # Real-time shipment tracking
│   ├── calculator/   # Pricing calculator
│   ├── shipments/    # Multi-step booking orders
│   └── dashboard/    # Portals for Customers, Drivers, and Admins
├── manage.py
├── requirements.txt
└── .env.example
```

---

## ⚙️ Installation & Development Guide

### 1. Prerequisites
Ensure you have the following installed on your machine:
- Python 3.10+
- PostgreSQL Server 14+
- `pip` (Python Package Installer)

### 2. Database Creation
Create a new PostgreSQL database:
```sql
CREATE DATABASE logix_db;
```

### 3. Setup Virtual Environment & Install Dependencies
```bash
# Clone the repository and navigate inside
cd logistika

# Create and activate virtual environment
python -m venv venv
# On Windows
venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env` and fill in your details:
```bash
cp .env.example .env
```
Update parameters such as `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `SECRET_KEY`.

### 5. Database Migrations
Generate tables, models, and establish relational links:
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create Superuser (Admin)
Create an administrative account to access the control panel:
```bash
python manage.py createsuperuser
```

### 7. Run Server
Start the local development server:
```bash
python manage.py runserver
```
Visit the platform at `http://127.0.0.1:8000/`.

---

## 🎯 Verification & Testing
To run the automated test suite verifying models, views, and workflow permissions:
```bash
python manage.py test
```

---

## 🚀 Live Demonstration Credentials
- **Admin Dashboard**: Accessible at `/dashboard/admin/` or `/admin/` (full controls).
- **Customer Dashboard**: Accessible at `/dashboard/customer/` (place orders, track invoices, view notifications).
- **Driver Dashboard**: Accessible at `/dashboard/driver/` (assigned routes, live locations, statistics).
