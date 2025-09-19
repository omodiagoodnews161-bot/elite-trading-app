# app.py
import streamlit as st
import pandas as pd
import sqlite3
import uuid
import random
from datetime import datetime, timedelta
import hashlib

DB = "site.db"

# -------------------- DB INIT --------------------
def init_db():
    conn = sqlite3.connect(DB, check_same_thread=False)
    cur = conn.cursor()
    
    # Create tables
    cur.execute("""CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY, 
                    email TEXT UNIQUE, 
                    password TEXT, 
                    fullname TEXT, 
                    created_at TEXT)""")
    
    cur.execute("""CREATE TABLE IF NOT EXISTS products (
                    id TEXT PRIMARY KEY, 
                    name TEXT, 
                    account_size INTEGER, 
                    price REAL, 
                    profit_target_pct REAL)""")
    
    cur.execute("""CREATE TABLE IF NOT EXISTS orders (
                    id TEXT PRIMARY KEY, 
                    user_id TEXT, 
                    product_id TEXT, 
                    status TEXT, 
                    created_at TEXT)""")
    
    # Add new columns if they don't exist (migration)
    try:
        cur.execute("ALTER TABLE products ADD COLUMN description TEXT DEFAULT 'Trading challenge with professional parameters'")
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    try:
        cur.execute("ALTER TABLE orders ADD COLUMN current_balance REAL")
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    conn.commit()
    return conn

def hash_password(password):
    """Hash password for basic security"""
    return hashlib.sha256(password.encode()).hexdigest()

conn = init_db()
cur = conn.cursor()

# Seed products if none exist
cur.execute("SELECT COUNT(1) FROM products")
if cur.fetchone()[0] == 0:
    products = [
        (str(uuid.uuid4()), "Student Challenge", 5000, 49.0, 8.0),
        (str(uuid.uuid4()), "Practitioner Challenge", 25000, 149.0, 5.0),
        (str(uuid.uuid4()), "Master Challenge", 100000, 529.0, 4.0),
    ]
    cur.executemany("INSERT INTO products VALUES (?, ?, ?, ?, ?)", products)
    
    # Update descriptions for existing products
    descriptions = [
        "Perfect for beginners looking to prove their trading skills",
        "For experienced traders ready for a bigger challenge", 
        "Elite challenge for professional traders"
    ]
    
    products_with_desc = cur.execute("SELECT id, name FROM products ORDER BY account_size").fetchall()
    for i, (pid, name) in enumerate(products_with_desc):
        if i < len(descriptions):
            cur.execute("UPDATE products SET description = ? WHERE id = ?", (descriptions[i], pid))
    
    conn.commit()

# -------------------- UI CONFIG --------------------
st.set_page_config(
    page_title="Prop Trading Platform",
    page_icon="💹",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ff6b6b;
    }
    .success-card {
        background-color: #e8f5e8;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #4CAF50;
    }
    .warning-card {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ffc107;
    }
</style>
""", unsafe_allow_html=True)

# -------------------- AUTH --------------------
def signup():
    st.subheader("📝 Create Your Trading Account")
    
    with st.form("signup_form"):
        email = st.text_input("📧 Email Address", placeholder="trader@example.com")
        name = st.text_input("👤 Full Name", placeholder="John Doe")
        pwd = st.text_input("🔑 Password", type="password", help="Minimum 6 characters")
        pwd_confirm = st.text_input("🔑 Confirm Password", type="password")
        
        terms = st.checkbox("I agree to the Terms & Conditions")
        submit = st.form_submit_button("Create Account", use_container_width=True)
        
        if submit:
            if not all([email, name, pwd, pwd_confirm]):
                st.error("⚠️ Please fill in all fields.")
            elif pwd != pwd_confirm:
                st.error("⚠️ Passwords don't match.")
            elif len(pwd) < 6:
                st.error("⚠️ Password must be at least 6 characters.")
            elif not terms:
                st.error("⚠️ Please accept the Terms & Conditions.")
            else:
                try:
                    uid = str(uuid.uuid4())
                    hashed_pwd = hash_password(pwd)
                    cur.execute("INSERT INTO users VALUES (?, ?, ?, ?, ?)", 
                                (uid, email, hashed_pwd, name, datetime.utcnow().isoformat()))
                    conn.commit()
                    st.success("✅ Account created successfully! Please login below.")
                except sqlite3.IntegrityError:
                    st.error("⚠️ Email already registered. Try logging in instead.")

def login():
    st.subheader("🔐 Welcome Back")
    
    with st.form("login_form"):
        email = st.text_input("📧 Email Address")
        pwd = st.text_input("🔑 Password", type="password")
        remember = st.checkbox("Remember me")
        submit = st.form_submit_button("Login", use_container_width=True)
        
        if submit:
            if not email or not pwd:
                st.error("⚠️ Please enter both email and password.")
            else:
                hashed_pwd = hash_password(pwd)
                cur.execute("SELECT id, fullname FROM users WHERE email=? AND password=?", (email, hashed_pwd))
                r = cur.fetchone()
                if r:
                    st.session_state.user = {"id": r[0], "name": r[1], "email": email}
                    st.success("✅ Login successful!")
                    st.rerun()
                else:
                    st.error("❌ Invalid email or password.")

def logout():
    if st.sidebar.button("🚪 Logout"):
        st.session_state.clear()
        st.rerun()

# -------------------- PAGES --------------------
def home_page():
    st.title("💹 Elite Prop Trading Platform")
    st.markdown("### Transform Your Trading Career with Professional Challenges")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        **Welcome to the future of prop trading!** 
        
        Our platform offers:
        - 🎯 **Realistic Trading Challenges** - Test your skills with real market conditions
        - 💰 **Multiple Account Sizes** - From $5K to $100K+ challenges
        - 📊 **Advanced Analytics** - Track your performance with detailed metrics
        - 🏆 **Profit Sharing** - Keep up to 80% of your profits
        - ⚡ **Fast Payouts** - Get paid within 24 hours of profit targets
        """)
        
        if st.button("🚀 Start Trading Challenge", use_container_width=True, type="primary"):
            st.switch_page("Products")
    
    with col2:
        st.image("https://images.unsplash.com/photo-1590283603385-17ffb3a7f29f?w=500", 
                caption="Professional Trading Environment")
    
    # Stats section
    st.markdown("---")
    st.subheader("📈 Platform Statistics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Active Traders", "2,547", delta="123")
    with col2:
        st.metric("Total Payouts", "$1.2M", delta="$45K")
    with col3:
        st.metric("Success Rate", "67%", delta="3%")
    with col4:
        st.metric("Avg. Profit", "$8,400", delta="$1,200")

def products_page():
    st.title("🎯 Trading Challenges")
    st.markdown("Choose your challenge level and start your prop trading journey")
    
    # Fetch products - handle missing description column gracefully
    try:
        rows = cur.execute("SELECT id, name, account_size, price, profit_target_pct, description FROM products").fetchall()
        has_description = True
    except sqlite3.OperationalError:
        # Fallback if description column doesn't exist
        rows = cur.execute("SELECT id, name, account_size, price, profit_target_pct FROM products").fetchall()
        has_description = False
    
    for i, row in enumerate(rows):
        if has_description:
            pid, name, size, price, pt, desc = row
        else:
            pid, name, size, price, pt = row
            # Default descriptions if column doesn't exist
            descriptions = [
                "Perfect for beginners looking to prove their trading skills",
                "For experienced traders ready for a bigger challenge", 
                "Elite challenge for professional traders"
            ]
            desc = descriptions[i] if i < len(descriptions) else "Professional trading challenge"
        
        with st.container():
            st.markdown("---")
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.subheader(f"🏆 {name}")
                st.write(desc)
                st.write(f"💰 **Account Size:** ${size:,}")
                st.write(f"🎯 **Profit Target:** {pt}% (${int(size * pt / 100):,})")
                st.write(f"📉 **Max Drawdown:** 5%")
                st.write(f"⏰ **Time Limit:** 30 days")
            
            with col2:
                st.metric(label="Challenge Fee", value=f"${price}")
                profit_amount = int(size * pt / 100)
                st.metric(label="Potential Profit", value=f"${profit_amount:,}")
            
            with col3:
                st.write("")  # spacing
                st.write("")  # spacing
                
                if st.button(f"🛒 Purchase {name}", key=f"buy_{pid}", use_container_width=True, type="primary"):
                    if "user" not in st.session_state:
                        st.warning("⚠️ Please login to purchase challenges.")
                    else:
                        # Create order - handle missing current_balance column gracefully
                        order_id = str(uuid.uuid4())
                        try:
                            cur.execute("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?)", 
                                        (order_id, st.session_state.user["id"], pid, "active", 
                                         datetime.utcnow().isoformat(), float(size)))
                        except sqlite3.OperationalError:
                            # Fallback if current_balance column doesn't exist
                            cur.execute("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", 
                                        (order_id, st.session_state.user["id"], pid, "active", 
                                         datetime.utcnow().isoformat()))
                        conn.commit()
                        st.success("✅ Challenge purchased! Check your dashboard.")
                        st.balloons()

def dashboard_page():
    if "user" not in st.session_state:
        st.warning("⚠️ Please login to access your dashboard.")
        return
    
    st.title(f"📊 Trading Dashboard")
    st.markdown(f"**Welcome back, {st.session_state.user['name']}!**")
    
    # Fetch user orders with product details - handle missing columns gracefully
    try:
        orders = cur.execute(
            """SELECT o.id, p.name, p.account_size, p.profit_target_pct, o.created_at, o.current_balance, o.status
               FROM orders o 
               JOIN products p ON o.product_id=p.id 
               WHERE o.user_id=? ORDER BY o.created_at DESC""", 
               (st.session_state.user["id"],)
        ).fetchall()
        has_current_balance = True
    except sqlite3.OperationalError:
        # Fallback if current_balance column doesn't exist
        orders = cur.execute(
            """SELECT o.id, p.name, p.account_size, p.profit_target_pct, o.created_at, o.status
               FROM orders o 
               JOIN products p ON o.product_id=p.id 
               WHERE o.user_id=? ORDER BY o.created_at DESC""", 
               (st.session_state.user["id"],)
        ).fetchall()
        has_current_balance = False
    
    if not orders:
        st.info("ℹ️ No active challenges. Purchase your first challenge to get started!")
        if st.button("Browse Challenges", use_container_width=True, type="primary"):
            st.switch_page("Products")
        return
    
    # Summary metrics
    total_challenges = len(orders)
    if has_current_balance:
        total_account_size = sum(order[2] for order in orders)
    else:
        total_account_size = sum(order[2] for order in orders)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Active Challenges", total_challenges)
    with col2:
        st.metric("Total Capital", f"${total_account_size:,}")
    with col3:
        avg_performance = random.uniform(-2, 8)  # Simulate performance
        st.metric("Avg. Performance", f"{avg_performance:.1f}%", delta=f"{avg_performance:.1f}%")
    
    st.markdown("---")
    
    # Individual challenge details
    for i, order in enumerate(orders):
        if has_current_balance:
            oid, pname, a_size, profit_target, created, current_balance, status = order
        else:
            oid, pname, a_size, profit_target, created, status = order
            current_balance = None
        
        with st.expander(f"🎯 {pname} — ${a_size:,}", expanded=True):
            col1, col2, col3, col4 = st.columns(4)
            
            # Calculate metrics
            if current_balance is None:
                # Simulate current balance if not in database
                days_since_start = (datetime.now() - datetime.fromisoformat(created.replace('T', ' '))).days + 1
                performance_factor = 1 + random.uniform(-0.05, 0.15)  # -5% to +15% overall performance
                current_balance = a_size * performance_factor
            
            profit_loss = current_balance - a_size
            profit_pct = (profit_loss / a_size) * 100
            target_amount = a_size * (profit_target / 100)
            
            col1.metric("Current Balance", f"${current_balance:,.2f}")
            col2.metric("P&L", f"${profit_loss:,.2f}", delta=f"{profit_pct:.2f}%")
            col3.metric("Profit Target", f"${target_amount:,.2f}")
            col4.metric("Status", status.title())
            
            # Generate realistic equity curve
            days_since_start = (datetime.now() - datetime.fromisoformat(created.replace('T', ' '))).days + 1
            days_to_show = min(days_since_start, 30)
            
            equity_data = []
            current_eq = a_size
            
            for day in range(days_to_show):
                date = datetime.fromisoformat(created.replace('T', ' ')) + timedelta(days=day)
                
                # Simulate realistic trading returns
                if day == 0:
                    daily_return = 0
                else:
                    daily_return = random.uniform(-0.03, 0.04)  # -3% to +4% daily range
                
                current_eq *= (1 + daily_return)
                equity_data.append({
                    'Date': date.strftime('%Y-%m-%d'),
                    'Equity': current_eq,
                    'Day': day + 1
                })
            
            # Update current balance in database if column exists
            if has_current_balance:
                try:
                    cur.execute("UPDATE orders SET current_balance = ? WHERE id = ?", (current_eq, oid))
                    conn.commit()
                except sqlite3.OperationalError:
                    pass  # Column doesn't exist, skip update
            
            df = pd.DataFrame(equity_data)
            st.line_chart(df.set_index('Date')['Equity'], height=300)
            
            # Progress bar for profit target
            progress = min(max(profit_pct / profit_target, 0), 1)
            st.progress(progress, text=f"Progress to target: {progress*100:.1f}%")
            
            st.caption(f"Started: {datetime.fromisoformat(created.replace('T', ' ')).strftime('%B %d, %Y')}")

def profile_page():
    if "user" not in st.session_state:
        st.warning("⚠️ Please login to access your profile.")
        return
    
    st.title("👤 Profile Settings")
    
    # Get user info
    user_info = cur.execute("SELECT email, fullname, created_at FROM users WHERE id=?", 
                           (st.session_state.user["id"],)).fetchone()
    
    if user_info:
        email, fullname, created_at = user_info
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Account Information")
            st.write(f"**Email:** {email}")
            st.write(f"**Full Name:** {fullname}")
            st.write(f"**Member Since:** {datetime.fromisoformat(created_at).strftime('%B %d, %Y')}")
        
        with col2:
            st.subheader("Account Statistics")
            # Count orders
            order_count = cur.execute("SELECT COUNT(*) FROM orders WHERE user_id=?", 
                                    (st.session_state.user["id"],)).fetchone()[0]
            st.metric("Total Challenges", order_count)

def login_page():
    tab1, tab2 = st.tabs(["🔐 Login", "📝 Sign Up"])
    with tab1: 
        login()
    with tab2: 
        signup()

# -------------------- SIDEBAR --------------------
def render_sidebar():
    with st.sidebar:
        st.markdown("### 💹 Prop Trading")
        
        if "user" in st.session_state:
            st.success(f"👋 Welcome, {st.session_state.user['name']}")
            logout()
        else:
            st.info("Please login to access all features")

# -------------------- ROUTER --------------------
render_sidebar()

# Navigation
if "user" in st.session_state:
    menu_options = ["🏠 Home", "🎯 Challenges", "📊 Dashboard", "👤 Profile"]
else:
    menu_options = ["🏠 Home", "🎯 Challenges", "🔐 Login/Signup"]

menu = st.sidebar.radio("📍 Navigation", menu_options)

if menu == "🏠 Home":
    home_page()
elif menu == "🎯 Challenges":
    products_page()
elif menu == "📊 Dashboard":
    dashboard_page()
elif menu == "👤 Profile":
    profile_page()
elif menu == "🔐 Login/Signup":
    login_page()

# Footer
st.markdown("---")
st.markdown("© 2025 Elite Prop Trading Platform. All rights reserved.")