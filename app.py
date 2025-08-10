import streamlit as st
import sqlite3
import tempfile
import os
from datetime import datetime
from fpdf import FPDF
import base64
from pdf_generator_new import generate_invoice_pdf_new

# Konfiguration der Streamlit-Seite
st.set_page_config(
    page_title="Glanzwerk Rechnungssystem",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Mehrsprachige Texte
TRANSLATIONS = {
    'de': {
        'title': 'Glanzwerk Rechnungssystem',
        'new_invoice': 'Neue Rechnung',
        'manage_services': 'Services verwalten',
        'customer_history': 'Kundenhistorie',
        'customer_details': 'Kundendetails',
        'customer_name': 'Kundenname',
        'license_plate': 'KFZ-Kennzeichen',
        'phone_optional': 'Telefon (optional)',
        'email_optional': 'E-Mail (optional)',
        'invoice_positions': 'Rechnungspositionen',
        'select_service': 'Service auswählen',
        'quantity': 'Anzahl',
        'add_service': 'Service hinzufügen',
        'remove': 'Entfernen',
        'payment_method': 'Zahlungsart',
        'cash': 'Bar',
        'card': 'Karte',
        'transfer': 'Überweisung',
        'paypal': 'PayPal',
        'subtotal': 'Zwischensumme',
        'vat': 'MwSt. (19%)',
        'total': 'Gesamtsumme',
        'discount': 'Stammkunden-Rabatt (10%)',
        'create_invoice': 'Rechnung erstellen',
        'customers': 'Kunden',
        'revenue': 'Umsatz',
        'statistics': 'Statistiken',
        'service_name': 'Service Name',
        'price': 'Preis',
        'save_changes': 'Änderungen speichern',
        'add_new_service': 'Neuen Service hinzufügen',
        'language': 'Sprache',
        'professional_car_care': 'Professionelle Fahrzeugpflege'
    },
    'en': {
        'title': 'Glanzwerk Billing System',
        'new_invoice': 'New Invoice',
        'manage_services': 'Manage Services',
        'customer_history': 'Customer History',
        'customer_details': 'Customer Details',
        'customer_name': 'Customer Name',
        'license_plate': 'License Plate',
        'phone_optional': 'Phone (optional)',
        'email_optional': 'E-Mail (optional)',
        'invoice_positions': 'Invoice Items',
        'select_service': 'Select Service',
        'quantity': 'Quantity',
        'add_service': 'Add Service',
        'remove': 'Remove',
        'payment_method': 'Payment Method',
        'cash': 'Cash',
        'card': 'Card',
        'transfer': 'Transfer',
        'paypal': 'PayPal',
        'subtotal': 'Subtotal',
        'vat': 'VAT (19%)',
        'total': 'Total',
        'discount': 'Regular Customer Discount (10%)',
        'create_invoice': 'Create Invoice',
        'customers': 'Customers',
        'revenue': 'Revenue',
        'statistics': 'Statistics',
        'service_name': 'Service Name',
        'price': 'Price',
        'save_changes': 'Save Changes',
        'add_new_service': 'Add New Service',
        'language': 'Language',
        'professional_car_care': 'Professional Car Care'
    },
    'ar': {
        'title': 'نظام فواتير جلانزفيرك',
        'new_invoice': 'فاتورة جديدة',
        'manage_services': 'إدارة الخدمات',
        'customer_history': 'تاريخ العملاء',
        'customer_details': 'تفاصيل العميل',
        'customer_name': 'اسم العميل',
        'license_plate': 'رقم السيارة',
        'phone_optional': 'الهاتف (اختياري)',
        'email_optional': 'البريد الإلكتروني (اختياري)',
        'invoice_positions': 'عناصر الفاتورة',
        'select_service': 'اختر الخدمة',
        'quantity': 'الكمية',
        'add_service': 'إضافة خدمة',
        'remove': 'إزالة',
        'payment_method': 'طريقة الدفع',
        'cash': 'نقداً',
        'card': 'بطاقة',
        'transfer': 'تحويل',
        'paypal': 'باي بال',
        'subtotal': 'المجموع الفرعي',
        'vat': 'ضريبة القيمة المضافة (19%)',
        'total': 'المجموع الكلي',
        'discount': 'خصم العملاء الدائمين (10%)',
        'create_invoice': 'إنشاء فاتورة',
        'customers': 'العملاء',
        'revenue': 'الإيرادات',
        'statistics': 'الإحصائيات',
        'service_name': 'اسم الخدمة',
        'price': 'السعر',
        'save_changes': 'حفظ التغييرات',
        'add_new_service': 'إضافة خدمة جديدة',
        'language': 'اللغة',
        'professional_car_care': 'العناية المهنية بالسيارات'
    }
}

# CSS für das professionelle Design mit Glanzwerk-Farben
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    /* Global Styles */
    .main {
        padding: 0;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    
    /* Sidebar Styles - Glanzwerk Green Theme */
    .css-1d391kg {
        background: linear-gradient(180deg, #1a4d2e 0%, #2d5016 100%);
        color: white;
    }
    
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #1a4d2e 0%, #2d5016 100%);
        color: white;
    }
    
    /* Header Styles with Logo */
    .main-header {
        background: linear-gradient(135deg, #1a4d2e 0%, #2d5016 50%, #5a9216 100%);
        color: white;
        padding: 2rem;
        margin: -1rem -1rem 2rem -1rem;
        text-align: center;
        box-shadow: 0 8px 32px rgba(26, 77, 46, 0.3);
        position: relative;
        overflow: hidden;
    }
    
    .main-header::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grain" width="100" height="100" patternUnits="userSpaceOnUse"><circle cx="25" cy="25" r="1" fill="white" opacity="0.05"/><circle cx="75" cy="75" r="1" fill="white" opacity="0.05"/><circle cx="50" cy="10" r="1" fill="white" opacity="0.05"/></pattern></defs><rect width="100" height="100" fill="url(%23grain)"/></svg>');
        pointer-events: none;
    }
    
    .logo-container {
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 1rem;
        position: relative;
        z-index: 1;
    }
    
    .logo-container img {
        height: 80px;
        margin-right: 1rem;
        filter: drop-shadow(0 4px 8px rgba(0, 0, 0, 0.3));
    }
    
    .main-header h1 {
        font-size: 2.8rem;
        margin-bottom: 0.5rem;
        font-weight: 800;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
        position: relative;
        z-index: 1;
        letter-spacing: -0.02em;
    }
    
    .main-header p {
        font-size: 1.3rem;
        opacity: 0.95;
        margin: 0;
        font-weight: 400;
        position: relative;
        z-index: 1;
    }
    
    .main-header .website-link {
        color: #f0f9ff;
        text-decoration: none;
        font-weight: 500;
        transition: all 0.3s ease;
        border-bottom: 1px solid transparent;
    }
    
    .main-header .website-link:hover {
        color: #fbbf24;
        border-bottom-color: #fbbf24;
        text-shadow: 0 0 10px rgba(251, 191, 36, 0.5);
    }
    
    /* Card Styles */
    .card {
        background: white;
        border-radius: 20px;
        padding: 2.5rem;
        box-shadow: 0 10px 40px rgba(26, 77, 46, 0.08);
        border: 1px solid rgba(90, 146, 22, 0.1);
        margin-bottom: 2rem;
        transition: all 0.3s ease;
    }
    
    .card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 50px rgba(26, 77, 46, 0.12);
    }
    
    .card-header {
        border-bottom: 3px solid #e5e7eb;
        padding-bottom: 1.5rem;
        margin-bottom: 2rem;
        position: relative;
    }
    
    .card-header::after {
        content: '';
        position: absolute;
        bottom: -3px;
        left: 0;
        width: 80px;
        height: 3px;
        background: linear-gradient(135deg, #5a9216 0%, #2d5016 100%);
        border-radius: 2px;
    }
    
    .card-header h2 {
        color: #1a4d2e;
        font-size: 1.8rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.025em;
    }
    
    /* Form Styles */
    .stTextInput > div > div > input {
        border-radius: 12px;
        border: 2px solid #e5e7eb;
        padding: 1rem;
        font-size: 1rem;
        transition: all 0.3s ease;
        background: #f9fafb;
        font-family: 'Inter', sans-serif;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #5a9216;
        box-shadow: 0 0 0 4px rgba(90, 146, 22, 0.1);
        background: white;
    }
    
    .stSelectbox > div > div > select {
        border-radius: 12px;
        border: 2px solid #e5e7eb;
        padding: 1rem;
        font-size: 1rem;
        background: #f9fafb;
        transition: all 0.3s ease;
        font-family: 'Inter', sans-serif;
    }
    
    .stSelectbox > div > div > select:focus {
        border-color: #5a9216;
        background: white;
    }
    
    .stNumberInput > div > div > input {
        border-radius: 12px;
        border: 2px solid #e5e7eb;
        padding: 1rem;
        font-size: 1rem;
        background: #f9fafb;
        transition: all 0.3s ease;
        font-family: 'Inter', sans-serif;
    }
    
    /* Button Styles */
    .stButton > button {
        background: linear-gradient(135deg, #5a9216 0%, #2d5016 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 1rem 2.5rem;
        font-size: 1.1rem;
        font-weight: 600;
        width: 100%;
        transition: all 0.3s ease;
        box-shadow: 0 6px 20px rgba(90, 146, 22, 0.3);
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-family: 'Inter', sans-serif;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 30px rgba(90, 146, 22, 0.4);
    }
    
    /* Service Item Styles */
    .service-item {
        background: #f8fdf9;
        border: 2px solid #e5f3e7;
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 1rem;
        transition: all 0.3s ease;
        position: relative;
    }
    
    .service-item:hover {
        border-color: #5a9216;
        background: #f0fdf4;
    }
    
    .service-item .remove-btn {
        position: absolute;
        top: 0.5rem;
        right: 0.5rem;
        background: #ef4444;
        color: white;
        border: none;
        border-radius: 50%;
        width: 24px;
        height: 24px;
        font-size: 12px;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    
    /* Invoice Preview Styles */
    .invoice-preview {
        background: linear-gradient(135deg, #f8fdf9 0%, #e5f3e7 100%);
        padding: 2.5rem;
        border-radius: 20px;
        border-left: 6px solid #5a9216;
        margin-top: 2rem;
        box-shadow: 0 6px 25px rgba(90, 146, 22, 0.08);
        position: relative;
    }
    
    .invoice-preview::before {
        content: '';
        position: absolute;
        top: 20px;
        right: 20px;
        width: 100px;
        height: 100px;
        background: linear-gradient(135deg, #5a9216 0%, #2d5016 100%);
        border-radius: 50%;
        opacity: 0.1;
    }
    
    .invoice-preview h2 {
        color: #1a4d2e;
        margin-bottom: 1.5rem;
        font-weight: 700;
        font-size: 1.8rem;
        position: relative;
        z-index: 1;
    }
    
    /* Stats Cards */
    .stat-card {
        background: white;
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        box-shadow: 0 6px 25px rgba(26, 77, 46, 0.08);
        border: 1px solid rgba(90, 146, 22, 0.1);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .stat-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(135deg, #5a9216 0%, #2d5016 100%);
    }
    
    .stat-card:hover {
        transform: translateY(-8px);
        box-shadow: 0 12px 35px rgba(26, 77, 46, 0.15);
    }
    
    .stat-number {
        font-size: 2.5rem;
        font-weight: 800;
        color: #5a9216;
        margin-bottom: 0.5rem;
        line-height: 1;
        font-family: 'Inter', sans-serif;
    }
    
    .stat-label {
        color: #6b7280;
        font-size: 1rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-family: 'Inter', sans-serif;
    }
    
    /* Discount Badge */
    .discount-badge {
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
        color: white;
        padding: 0.6rem 1.2rem;
        border-radius: 25px;
        font-weight: bold;
        display: inline-block;
        margin-left: 10px;
        box-shadow: 0 4px 15px rgba(239, 68, 68, 0.3);
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-size: 0.9rem;
        font-family: 'Inter', sans-serif;
    }
    
    /* Success Message */
    .success-message {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        padding: 1.5rem 2rem;
        border-radius: 15px;
        margin: 1.5rem 0;
        font-weight: 500;
        box-shadow: 0 6px 20px rgba(16, 185, 129, 0.3);
        font-size: 1.1rem;
        font-family: 'Inter', sans-serif;
    }
    
    /* Menu Items - Updated with better contrast */
    .menu-item {
        padding: 1rem 1.5rem;
        margin: 0.8rem 0;
        border-radius: 12px;
        cursor: pointer;
        transition: all 0.3s ease;
        color: #f0f9ff;
        font-weight: 500;
        font-size: 1.1rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-family: 'Inter', sans-serif;
    }
    
    .menu-item:hover {
        background: rgba(255, 255, 255, 0.15);
        transform: translateX(8px);
    }
    
    .menu-item.active {
        background: rgba(255, 255, 255, 0.2);
        border-left: 5px solid white;
    }
    
    /* Language Selector */
    .language-selector {
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 1000;
        background: white;
        border-radius: 10px;
        padding: 0.5rem;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
    }
    
    /* Footer */
    .footer {
        text-align: center;
        padding: 3rem 2rem;
        color: #6b7280;
        font-size: 1rem;
        margin-top: 4rem;
        border-top: 2px solid #e5e7eb;
        background: #f9fafb;
        font-family: 'Inter', sans-serif;
    }
    
    .footer a {
        color: #5a9216;
        text-decoration: none;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .footer a:hover {
        color: #2d5016;
        text-decoration: underline;
    }
    
    /* Responsive Design */
    @media (max-width: 768px) {
        .main-header h1 {
            font-size: 2.2rem;
        }
        
        .main-header p {
            font-size: 1.1rem;
        }
        
        .card {
            padding: 1.5rem;
        }
        
        .main-header {
            padding: 2rem 1rem;
        }
        
        .logo-container img {
            height: 60px;
        }
    }
    
    /* Custom Radio Button Styles */
    .stRadio > div {
        gap: 1rem;
    }
    
    .stRadio > div > label {
        background: rgba(255, 255, 255, 0.1);
        padding: 0.8rem 1.2rem;
        border-radius: 10px;
        transition: all 0.3s ease;
        cursor: pointer;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-family: 'Inter', sans-serif;
    }
    
    .stRadio > div > label:hover {
        background: rgba(255, 255, 255, 0.2);
        transform: translateX(5px);
    }
    
    /* Expander Styles */
    .streamlit-expanderHeader {
        background: #f8fdf9;
        border-radius: 10px;
        padding: 1rem;
        font-weight: 600;
        color: #1a4d2e;
        font-family: 'Inter', sans-serif;
    }
    
    .streamlit-expanderContent {
        background: white;
        border-radius: 0 0 10px 10px;
        padding: 1.5rem;
        border: 1px solid #e5f3e7;
        border-top: none;
    }
    
    /* Add Service Button */
    .add-service-btn {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.75rem 1.5rem;
        font-size: 1rem;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
        margin-top: 1rem;
        font-family: 'Inter', sans-serif;
    }
    
    .add-service-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(16, 185, 129, 0.3);
    }
</style>
""", unsafe_allow_html=True)

def init_db():
    """Initialisiert die SQLite-Datenbank"""
    conn = sqlite3.connect('glanzwerk.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            phone TEXT,
            email TEXT,
            created_date TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS visits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            visit_date TEXT NOT NULL,
            services TEXT NOT NULL,
            total_amount REAL NOT NULL,
            payment_method TEXT DEFAULT 'Bar',
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS service_prices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            service_name TEXT NOT NULL UNIQUE,
            price REAL NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def get_service_prices():
    """Lädt Service-Preise aus der Datenbank"""
    conn = sqlite3.connect('glanzwerk.db')
    c = conn.cursor()
    c.execute('SELECT service_name, price FROM service_prices')
    prices = dict(c.fetchall())
    conn.close()
    
    # Fallback auf Standard-Preise, falls Datenbank leer ist
    if not prices:
        default_prices = {
            'Grundreinigung': 50.0,
            'Intensivreinigung': 80.0,
            'Premium-Wäsche': 120.0,
            'Polster- & Teppichreinigung': 60.0,
            'Motorwäsche': 40.0,
            'Felgenreinigung': 25.0,
            'Innenraumreinigung': 45.0,
            'Lackversiegelung': 150.0,
            'Keramikversiegelung': 300.0,
            'Unterbodenwäsche': 35.0,
            'Wachsversiegelung': 80.0,
            'Scheibenreinigung': 20.0
        }
        save_service_prices(default_prices)
        return default_prices
    return prices

def save_service_prices(prices):
    """Speichert Service-Preise in der Datenbank"""
    conn = sqlite3.connect('glanzwerk.db')
    c = conn.cursor()
    for service_name, price in prices.items():
        c.execute('''
            INSERT OR REPLACE INTO service_prices (service_name, price) 
            VALUES (?, ?)
        ''', (service_name, price))
    conn.commit()
    conn.close()

def add_customer(name, phone="", email=""):
    """Fügt einen Kunden hinzu oder gibt die ID zurück, falls er bereits existiert"""
    conn = sqlite3.connect('glanzwerk.db')
    c = conn.cursor()
    try:
        c.execute('INSERT INTO customers (name, phone, email) VALUES (?, ?, ?)', (name, phone, email))
        conn.commit()
        return c.lastrowid
    except sqlite3.IntegrityError:
        # Kunde existiert bereits, gib seine ID zurück
        c.execute('SELECT id FROM customers WHERE name = ?', (name,))
        return c.fetchone()[0]
    finally:
        conn.close()

def record_visit(customer_id, services, total_amount, payment_method="Bar"):
    """Zeichnet einen Besuch auf"""
    conn = sqlite3.connect('glanzwerk.db')
    c = conn.cursor()
    services_str = ", ".join([f"{service} (x{qty})" for service, qty in services])
    c.execute('INSERT INTO visits (customer_id, visit_date, services, total_amount, payment_method) VALUES (?, DATE(\'now\'), ?, ?, ?)', 
              (customer_id, services_str, total_amount, payment_method))
    conn.commit()
    conn.close()

def get_customer_visits(customer_id):
    """Gibt die Anzahl der Besuche eines Kunden zurück"""
    conn = sqlite3.connect('glanzwerk.db')
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM visits WHERE customer_id = ?', (customer_id,))
    count = c.fetchone()[0]
    conn.close()
    return count

def get_all_customers():
    """Gibt alle Kunden zurück"""
    conn = sqlite3.connect('glanzwerk.db')
    c = conn.cursor()
    c.execute('SELECT * FROM customers ORDER BY name')
    customers = c.fetchall()
    conn.close()
    return customers

def get_customer_history(customer_id):
    """Gibt die Besuchshistorie eines Kunden zurück"""
    conn = sqlite3.connect('glanzwerk.db')
    c = conn.cursor()
    c.execute('''
        SELECT visit_date, services, total_amount, payment_method 
        FROM visits 
        WHERE customer_id = ? 
        ORDER BY visit_date DESC
    ''', (customer_id,))
    history = c.fetchall()
    conn.close()
    return history

def get_total_revenue():
    """Gibt den Gesamtumsatz zurück"""
    conn = sqlite3.connect('glanzwerk.db')
    c = conn.cursor()
    c.execute('SELECT SUM(total_amount) FROM visits WHERE total_amount IS NOT NULL')
    result = c.fetchone()[0]
    conn.close()
    return result if result else 0

def get_total_customers():
    """Gibt die Gesamtanzahl der Kunden zurück"""
    conn = sqlite3.connect('glanzwerk.db')
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM customers')
    count = c.fetchone()[0]
    conn.close()
    return count

def get_text(key, lang='de'):
    """Gibt übersetzten Text zurück"""
    return TRANSLATIONS.get(lang, TRANSLATIONS['de']).get(key, key)

def sidebar_menu():
    """Erstellt das Seitenmenü mit Statistiken"""
    # Sprachauswahl
    if 'language' not in st.session_state:
        st.session_state.language = 'de'
    
    lang_options = {'Deutsch': 'de', 'English': 'en', 'العربية': 'ar'}
    selected_lang = st.sidebar.selectbox(
        get_text('language', st.session_state.language),
        options=list(lang_options.keys()),
        index=list(lang_options.values()).index(st.session_state.language)
    )
    st.session_state.language = lang_options[selected_lang]
    
    lang = st.session_state.language
    
    st.sidebar.markdown(f"""
    <div style="text-align: center; padding: 2rem 0; color: #f0f9ff;">
        <h1 style="font-size: 1.8rem; margin-bottom: 0.5rem; font-weight: 800;">GLANZWERK</h1>
        <p style="font-size: 0.9rem; opacity: 0.8; margin: 0;">RECHNUNGSSYSTEM</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Menü-Optionen
    menu_options = [
        (get_text('new_invoice', lang), "neue_rechnung"),
        (get_text('manage_services', lang), "services_verwalten"),
        (get_text('customer_history', lang), "kundenhistorie")
    ]
    
    selected_page = st.sidebar.radio(
        get_text('title', lang).replace('Glanzwerk ', ''),
        options=[option[1] for option in menu_options],
        format_func=lambda x: next(option[0] for option in menu_options if option[1] == x),
        key="menu_selection"
    )
    
    # Statistiken
    st.sidebar.markdown(f"### {get_text('statistics', lang)}")
    
    total_customers = get_total_customers()
    total_revenue = get_total_revenue()
    
    st.sidebar.markdown(f"""
    <div class="stat-card">
        <div class="stat-number">{total_customers}</div>
        <div class="stat-label">{get_text('customers', lang)}</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.sidebar.markdown(f"""
    <div class="stat-card">
        <div class="stat-number">{total_revenue:.2f}€</div>
        <div class="stat-label">{get_text('revenue', lang)}</div>
    </div>
    """, unsafe_allow_html=True)
    
    return selected_page

def neue_rechnung_page():
    """Seite für neue Rechnung"""
    lang = st.session_state.language
    
    # Header mit Logo
    logo_path = "Glanzwerk_logo.png"
    if os.path.exists(logo_path):
        with open(logo_path, "rb") as f:
            logo_data = base64.b64encode(f.read()).decode()
        
        st.markdown(f"""
        <div class="main-header">
            <div class="logo-container">
                <img src="data:image/png;base64,{logo_data}" alt="Glanzwerk Logo">
                <div>
                    <h1>{get_text('new_invoice', lang)}</h1>
                    <p>{get_text('professional_car_care', lang)} - <a href="https://glanzwerk-rheinland.de/" target="_blank" class="website-link">glanzwerk-rheinland.de</a></p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="main-header">
            <h1>{get_text('new_invoice', lang)}</h1>
            <p>{get_text('professional_car_care', lang)} - <a href="https://glanzwerk-rheinland.de/" target="_blank" class="website-link">glanzwerk-rheinland.de</a></p>
        </div>
        """, unsafe_allow_html=True)
    
    # Kundendetails
    st.markdown(f"""
    <div class="card">
        <div class="card-header">
            <h2>{get_text('customer_details', lang)}</h2>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        customer_name = st.text_input(get_text('customer_name', lang), placeholder=get_text('customer_name', lang))
        license_plate = st.text_input(get_text('license_plate', lang), placeholder="z.B. NR-AB 1234")
    
    with col2:
        phone = st.text_input(get_text('phone_optional', lang), placeholder=get_text('phone_optional', lang))
        email = st.text_input(get_text('email_optional', lang), placeholder=get_text('email_optional', lang))
    
    # Rechnungspositionen
    st.markdown(f"""
    <div class="card-header">
        <h2>{get_text('invoice_positions', lang)}</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Service-Preise laden
    SERVICE_PRICES = get_service_prices()
    
    # Session State für ausgewählte Services
    if 'selected_services' not in st.session_state:
        st.session_state.selected_services = []
    
    # Service hinzufügen
    col1, col2, col3 = st.columns([3, 1, 1])
    
    with col1:
        selected_service = st.selectbox(
            get_text('select_service', lang),
            options=list(SERVICE_PRICES.keys()),
            format_func=lambda x: f"{x} ({SERVICE_PRICES[x]:.2f}€)"
        )
    
    with col2:
        quantity = st.number_input(get_text('quantity', lang), min_value=1, value=1)
    
    with col3:
        st.write("")  # Spacer
        if st.button(get_text('add_service', lang)):
            st.session_state.selected_services.append((selected_service, quantity))
            st.rerun()
    
    # Ausgewählte Services anzeigen
    if st.session_state.selected_services:
        st.markdown("### Ausgewählte Services")
        
        for i, (service, qty) in enumerate(st.session_state.selected_services):
            with st.form(key=f"service_form_{i}"):
                col_service, col_qty, col_price, col_remove = st.columns([3, 1, 1, 1])
                
                with col_service:
                    st.write(f"**{service}**")
                with col_qty:
                    st.write(f"{get_text('quantity', lang)}: {qty}")
                with col_price:
                    st.write(f"{SERVICE_PRICES[service] * qty:.2f}€")
                with col_remove:
                    if st.form_submit_button(get_text('remove', lang), use_container_width=False):
                        st.session_state.selected_services.pop(i)
                        st.rerun()
        
        # Zahlungsart
        payment_method = st.selectbox(
            get_text('payment_method', lang),
            [get_text('cash', lang), get_text('card', lang), get_text('transfer', lang), get_text('paypal', lang)]
        )
        
        # Berechnung
        subtotal = sum(SERVICE_PRICES[service] * qty for service, qty in st.session_state.selected_services)
        
        # Prüfen ob Stammkunde (mehr als 5 Besuche)
        is_regular_customer = False
        if customer_name:
            try:
                customer_id = add_customer(customer_name, phone, email)
                visits = get_customer_visits(customer_id)
                is_regular_customer = visits >= 5
            except:
                pass
        
        discount = subtotal * 0.1 if is_regular_customer else 0
        discounted_subtotal = subtotal - discount
        vat = discounted_subtotal * 0.19
        total = discounted_subtotal + vat
        
        # Rechnungsvorschau
        st.markdown(f"""
        <div class="invoice-preview">
            <h2>Rechnungsvorschau</h2>
            <p><strong>{get_text('subtotal', lang)}:</strong> {subtotal:.2f}€</p>
            {f'<p><strong>{get_text("discount", lang)}:</strong> -{discount:.2f}€ <span class="discount-badge">Stammkunde</span></p>' if is_regular_customer else ''}
            <p><strong>{get_text('vat', lang)}:</strong> {vat:.2f}€</p>
            <hr>
            <p style="font-size: 1.2rem;"><strong>{get_text('total', lang)}:</strong> {total:.2f}€</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Rechnung erstellen
        if st.button(get_text('create_invoice', lang), type="primary"):
            if customer_name:
                try:
                    customer_id = add_customer(customer_name, phone, email)
                    record_visit(customer_id, st.session_state.selected_services, total, payment_method)
                    
                    # PDF generieren
                    pdf_path = generate_invoice_pdf_new(
                        customer_name, license_plate, phone, email,
                        st.session_state.selected_services, SERVICE_PRICES,
                        payment_method, is_regular_customer
                    )
                    
                    # PDF zum Download anbieten
                    with open(pdf_path, "rb") as pdf_file:
                        st.download_button(
                            label="📄 Rechnung als PDF herunterladen",
                            data=pdf_file.read(),
                            file_name=f"Rechnung_{customer_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                            mime="application/pdf"
                        )
                    
                    st.markdown(f"""
                    <div class="success-message">
                        ✅ Rechnung erfolgreich erstellt für {customer_name}!
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Services zurücksetzen
                    st.session_state.selected_services = []
                    
                    # Temporäre PDF-Datei löschen
                    if os.path.exists(pdf_path):
                        os.remove(pdf_path)
                        
                except Exception as e:
                    st.error(f"Fehler beim Erstellen der Rechnung: {str(e)}")
            else:
                st.error("Bitte geben Sie einen Kundennamen ein.")

def services_verwalten_page():
    """Seite für Service-Verwaltung"""
    lang = st.session_state.language
    
    st.markdown(f"""
    <div class="main-header">
        <h1>{get_text('manage_services', lang)}</h1>
        <p>{get_text('professional_car_care', lang)} - <a href="https://glanzwerk-rheinland.de/" target="_blank" class="website-link">glanzwerk-rheinland.de</a></p>
    </div>
    """, unsafe_allow_html=True)
    
    # Service-Preise laden
    SERVICE_PRICES = get_service_prices()
    
    st.markdown(f"""
    <div class="card">
        <div class="card-header">
            <h2>{get_text('manage_services', lang)}</h2>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Bestehende Services bearbeiten
    updated_prices = {}
    
    for service_name, current_price in SERVICE_PRICES.items():
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.write(f"**{service_name}**")
        
        with col2:
            new_price = st.number_input(
                f"{get_text('price', lang)} (€)",
                value=float(current_price),
                min_value=0.0,
                step=0.5,
                key=f"price_{service_name}"
            )
            updated_prices[service_name] = new_price
    
    # Neuen Service hinzufügen
    st.markdown(f"### {get_text('add_new_service', lang)}")
    
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        new_service_name = st.text_input(get_text('service_name', lang))
    
    with col2:
        new_service_price = st.number_input(f"{get_text('price', lang)} (€)", min_value=0.0, step=0.5)
    
    with col3:
        st.write("")  # Spacer
        if st.button(get_text('add_new_service', lang)):
            if new_service_name and new_service_price > 0:
                updated_prices[new_service_name] = new_service_price
                save_service_prices(updated_prices)
                st.success(f"Service '{new_service_name}' wurde hinzugefügt!")
                st.rerun()
            else:
                st.error("Bitte geben Sie einen gültigen Service-Namen und Preis ein.")
    
    # Änderungen speichern
    if st.button(get_text('save_changes', lang), type="primary"):
        save_service_prices(updated_prices)
        st.success("Preise wurden erfolgreich aktualisiert!")
        st.rerun()

def kundenhistorie_page():
    """Seite für Kundenhistorie"""
    lang = st.session_state.language
    
    st.markdown(f"""
    <div class="main-header">
        <h1>{get_text('customer_history', lang)}</h1>
        <p>{get_text('professional_car_care', lang)} - <a href="https://glanzwerk-rheinland.de/" target="_blank" class="website-link">glanzwerk-rheinland.de</a></p>
    </div>
    """, unsafe_allow_html=True)
    
    customers = get_all_customers()
    
    if customers:
        st.markdown(f"""
        <div class="card">
            <div class="card-header">
                <h2>{get_text('customer_history', lang)}</h2>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        for customer in customers:
            customer_id, name, phone, email, created_date = customer
            history = get_customer_history(customer_id)
            
            with st.expander(f"👤 {name} ({len(history)} Besuche)"):
                if phone:
                    st.write(f"📞 **Telefon:** {phone}")
                if email:
                    st.write(f"📧 **E-Mail:** {email}")
                st.write(f"📅 **Kunde seit:** {created_date}")
                
                if history:
                    st.write("### Besuchshistorie")
                    for visit in history:
                        visit_date, services, total_amount, payment_method = visit
                        st.write(f"**{visit_date}** - {services} - {total_amount:.2f}€ ({payment_method})")
                else:
                    st.write("Noch keine Besuche verzeichnet.")
    else:
        st.info("Noch keine Kunden in der Datenbank.")

def main():
    """Hauptfunktion"""
    # Datenbank initialisieren
    init_db()
    
    # Seitenmenü
    selected_page = sidebar_menu()
    
    # Seiten-Routing
    if selected_page == "neue_rechnung":
        neue_rechnung_page()
    elif selected_page == "services_verwalten":
        services_verwalten_page()
    elif selected_page == "kundenhistorie":
        kundenhistorie_page()

if __name__ == "__main__":
    main()

