from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_file, make_response
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import numpy as np
import os
import re
from datetime import datetime, timedelta
from models import db, User, DetectionHistory, ReportedMessage, OffensiveWord, SocialProfile, SocialComment
from fpdf import FPDF

app = Flask(__name__)
app.secret_key = 'super_secret_key_for_demo'

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cyberguard.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db.init_app(app)

# Create tables and seed initial data
with app.app_context():
    db.create_all()
    
    # Create admin user if doesn't exist
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            password='password123',
            email='admin@cyberguard.com',
            display_name='Administrator',
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()
        print("Admin user created successfully!")
    
    # Create test user if doesn't exist
    tester = User.query.filter_by(username='tester').first()
    if not tester:
        tester = User(
            username='tester',
            password='testing123',
            email='tester@cyberguard.com',
            display_name='Demo Tester',
            role='user'
        )
        db.session.add(tester)
        db.session.commit()
        print("Demo tester user created successfully!")

    # Seed sample data for detections if empty
    if DetectionHistory.query.count() == 0:
        sample_detections = [
            {'text': 'You are such a loser, nobody likes you', 'result': 'bullying', 'confidence': 87.3, 'sentiment': 'Negative'},
            {'text': 'Great work on the presentation!', 'result': 'non-bullying', 'confidence': 92.1, 'sentiment': 'Positive'},
            {'text': 'Shut up, you idiot!', 'result': 'bullying', 'confidence': 68.9, 'sentiment': 'Angry'},
            {'text': 'Yeah right, you are such a genius loser', 'result': 'bullying', 'confidence': 68.9, 'sentiment': 'Sarcastic'},
            {'text': 'This is a great day!', 'result': 'non-bullying', 'confidence': 76.5, 'sentiment': 'Positive'},
            {'text': 'Stop being so annoying and ugly', 'result': 'bullying', 'confidence': 85.2, 'sentiment': 'Angry'},
            {'text': 'I love this community, everyone is so kind', 'result': 'non-bullying', 'confidence': 94.7, 'sentiment': 'Positive'},
            {'text': 'You are stupid and worthless', 'result': 'bullying', 'confidence': 91.4, 'sentiment': 'Negative'},
        ]
        for d in sample_detections:
            entry = DetectionHistory(
                text=d['text'],
                result=d['result'],
                confidence=d['confidence'],
                sentiment=d['sentiment'],
                language='English'
            )
            db.session.add(entry)
        
        # Seed offensive words
        words = {'stupid': 3, 'loser': 2, 'idiot': 1, 'ugly': 2, 'annoying': 1}
        for word, count in words.items():
            ow = OffensiveWord(word=word, count=count)
            db.session.add(ow)
            
        # Seed reports
        reports = [
            {'text': 'Yeah right, you are such a genius loser', 'result': 'bullying'},
            {'text': 'This is a great day!', 'result': 'non-bullying'},
            {'text': 'Stop being so annoying and ugly', 'result': 'bullying'},
        ]
        for r in reports:
            msg = ReportedMessage(text=r['text'], result=r['result'])
            db.session.add(msg)
            
        db.session.commit()
        print("Sample data seeded successfully!")
# --- Advanced NLP Lexicon ---
positive_words = {"love", "good", "great", "nice", "happy", "amazing", "funny", "excellent", "wonderful", "kind", "safe", "better", "thanks", "thank"}
negative_words = {"hate", "stupid", "ugly", "loser", "idiot", "die", "kill", "bad", "annoying", "boring", "toxic", "shut up", "sad", "unhappy", "lonely", "depressed", "hurt", "scared", "afraid", "worried"}
angry_words = {"angry", "mad", "furious", "pissed", "shut", "stop", "never", "hell", "worst", "garbage", "frustrated", "annoyed"}
sarcastic_patterns = ["yeah right", "wow", "oh sure", "bravo", "great job", "smart", "genius", "amazing", "wonderful"]

# --- PDF Report Class ---
class CyberGuardReport(FPDF):
    def header(self):
        # Draw a technical background line at top
        self.set_draw_color(0, 242, 255) # Neon Cyan
        self.set_line_width(0.5)
        self.line(10, 10, 200, 10)
        
        # Logo text
        self.set_font("Helvetica", "B", 20)
        self.set_text_color(2, 6, 23) # obsidian dark for text
        self.cell(0, 15, "CYBERGUARD SECURITY REPORT", 0, 1, "C")
        
        self.set_font("Helvetica", "I", 10)
        self.set_text_color(100)
        self.cell(0, 5, "AI-Powered Cyberbullying Detection System", 0, 1, "C")
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128)
        self.cell(0, 10, f"Page {self.page_no()} | CyberGuard Digital Safety Platform", 0, 0, "C")

def analyze_advanced_tone(text):
    # Standardize text for better matching (remove extra spaces, handle contractions)
    text_clean = text.lower().replace("n't", " not").replace("'s", " is")
    text_clean = re.sub(r'[^\w\s]', ' ', text_clean) # Remove punctuation symbols
    words = text_clean.split()
    
    # Emotion detection with improved pattern matching
    emotion = "Neutral"
    
    # Check for specific strong emotions first
    if any(word in words for word in angry_words):
        emotion = "Angry"
    elif (any(pattern in text_clean for pattern in sarcastic_patterns) or "love how" in text_clean) and (any(word in words for word in negative_words) or "not" in words):
        emotion = "Sarcastic"
    elif any(word in words for word in positive_words):
        # Improved negation detection (check if 'not' or similar prefix nearby)
        # We check the 3 words before the positive word
        positive_found = False
        for p_word in positive_words:
            if p_word in words:
                idx = words.index(p_word)
                negators = {"not", "no", "never", "none", "isnt", "dont", "cant"}
                # Look back up to 2 words
                relevant_slice = words[max(0, idx-2):idx]
                if any(neg in relevant_slice for neg in negators):
                    emotion = "Negative"
                    positive_found = True
                    break
        if not positive_found:
            emotion = "Positive"
    elif any(word in words for word in negative_words):
        emotion = "Negative"
        
    # Language detection (keep existing logic but use cleaned text for character checks if needed)
    language = "English"
    if any(char in text for char in ["¿", "¡", "á", "é", "í", "ó", "ú", "ñ"]): language = "Spanish"
    elif any(char in text for char in ["ç", "â", "ê", "î", "ô", "û", "à", "è"]): language = "French"
    elif any(char in text for char in ["ä", "ö", "ü", "ß"]): language = "German"
    
    return emotion, language

def sync_social_data(user_id):
    import random
    user = User.query.get(user_id)
    if not user: return
    
    profiles = SocialProfile.query.filter_by(user_id=user_id, is_active=True).all()
    if not profiles: return
    
    # Sample data pool for simulation
    sample_pool = [
        ("I love your new video!", "Safe"),
        ("You are so talented", "Safe"),
        ("This is the worst content ever, unsubscribe", "Offensive Language"),
        ("I'm going to track you down and hurt you for that", "Threats"),
        ("Get out of our country, we don't want you", "Hate Speech"),
        ("Stop posting, nobody likes you here", "Harassment"),
        ("Your religion is a joke and so are you", "Hate Speech"),
        ("I will kill you if I see you in public", "Threats"),
        ("You look so ugly in this photo", "Offensive Language"),
        ("Can we do a collab sometime?", "Safe")
    ]
    
    new_comments = []
    for profile in profiles:
        # Simulate fetching 2-3 new comments per platform
        num_to_fetch = random.randint(1, 3)
        for _ in range(num_to_fetch):
            text, _ = random.choice(sample_pool)
            
            # Check if this exact text for this platform was already fetched recently (to avoid duplicates)
            existing = SocialComment.query.filter_by(user_id=user_id, platform=profile.platform, text=text).first()
            if existing: continue
            
            # Analyze text
            text_vec = vectorizer.transform([text])
            prediction = model.predict(text_vec)[0]
            
            # Map predictions to strict user categories
            # Safe, Offensive Language, Harassment, Cyberbullying, Hate Speech, Threats
            final_class = "Safe"
            if prediction == 'bullying': final_class = "Harassment"
            elif prediction == 'hate_speech': final_class = "Hate Speech"
            elif prediction == 'threats': final_class = "Threats"
            
            # Keyword overrides for better accuracy
            t_lower = text.lower()
            if any(w in t_lower for w in ['stupid', 'ugly', 'loser', 'trash']): final_class = "Offensive Language"
            if any(w in t_lower for w in ['kill', 'hurt', 'track you down', 'hurt you']): final_class = "Threats"
            
            comment = SocialComment(
                user_id=user_id,
                platform=profile.platform,
                author=f"User_{random.randint(100,999)}",
                text=text,
                classification=final_class,
                timestamp=datetime.utcnow()
            )
            db.session.add(comment)
            new_comments.append(comment)
            
    db.session.commit()
    return len(new_comments)

def track_offensive_words(text):
    text_lower = text.lower()
    for word in negative_words:
        if word in text_lower:
            ow = OffensiveWord.query.filter_by(word=word).first()
            if ow:
                ow.count += 1
            else:
                ow = OffensiveWord(word=word, count=1)
                db.session.add(ow)
    db.session.commit()

# --- Training Data & Model Training ---
train_data = [
    # Bullying - Harassment & Insults
    ("You are stupid and ugly", "bullying"),
    ("I hate you, go die", "bullying"),
    ("You are a loser", "bullying"),
    ("Stop being so annoying", "bullying"),
    ("Get lost you idiot", "bullying"),
    ("bigot", "bullying"),
    ("kill yourself", "bullying"),
    ("nobody likes you", "bullying"),
    ("you are worthless", "bullying"),
    ("everyone hates you", "bullying"),
    ("you're a mistake", "bullying"),
    ("ugly piece of garbage", "bullying"),
    ("shut up loser", "bullying"),
    ("dumbest person alive", "bullying"),
    ("you look like a monster", "bullying"),
    ("why do you even exist", "bullying"),
    ("go away forever", "bullying"),
    
    # Bullying - Threats & Severe
    ("I will destroy you", "bullying"),
    ("better watch your back", "bullying"),
    ("I'm going to find where you live", "bullying"),
    ("don't show your face again", "bullying"),
    ("ending you tonight", "bullying"),
    
    # Bullying - Subtle/Sarcastic
    ("Oh look, the genius is here... not.", "bullying"),
    ("Wow, you're so smart it's almost sad.", "bullying"),
    ("Nobody cares about what you think.", "bullying"),
    ("Keep talking, maybe someone will care one day.", "bullying"),
    ("You think you're cool but you're not.", "bullying"),
    
    # Non-Bullying - Friendly & Neutral
    ("Have a nice day", "non-bullying"),
    ("I love this song", "non-bullying"),
    ("The weather is great", "non-bullying"),
    ("Good job on the project", "non-bullying"),
    ("Let's meet up later", "non-bullying"),
    ("This is a test comment", "non-bullying"),
    ("You are funny", "non-bullying"),
    ("I agree with your point", "non-bullying"),
    ("What a beautiful sunset", "non-bullying"),
    ("I'm so excited for the weekend", "non-bullying"),
    ("Happy birthday to my best friend", "non-bullying"),
    ("Thanks for the help today", "non-bullying"),
    ("The food was delicious", "non-bullying"),
    ("See you tomorrow at school", "non-bullying"),
    ("Great presentation by the way", "non-bullying"),
    ("I really like your hair today", "non-bullying"),
    
    # Non-Bullying - Tricky/False Positive avoidance
    ("I'm killing it at work today!", "non-bullying"),
    ("This movie is to die for", "non-bullying"),
    ("I'm a loser for missing that flight", "non-bullying"),
    ("That joke was so funny I'm dead", "non-bullying"),
    ("I'm gonna kill these exams!", "non-bullying"),
    ("Stop being so funny, my stomach hurts", "non-bullying"),
    ("You're a life saver", "non-bullying"),
    ("I love you to death!", "non-bullying"),
    ("This pizza is insane", "non-bullying"),
    ("I would kill for some ice cream right now", "non-bullying"),
    ("That dress is to die for", "non-bullying"),
    ("I'm dying of laughter", "non-bullying"),
    ("You killed that solo!", "non-bullying"),
    ("I'm such a dork sometimes", "non-bullying"),
    ("My boss is killing me with this workload", "non-bullying"),
    ("I'm so dead after that workout", "non-bullying"),
    ("Don't kill the mood guys", "non-bullying"),
    ("I hate it when you're sad", "non-bullying"),
    ("Shut up and dance with me", "non-bullying"),
    ("You are not a loser", "non-bullying"),
    ("You are not stupid", "non-bullying"),
    ("I would kill for some ice cream", "non-bullying"),
    ("That joke was a killer!", "non-bullying"),
    ("You are killing it!", "non-bullying"),
    ("Not a single person thinks you're bad", "non-bullying"),
    ("You are far from being a loser", "non-bullying"),
    ("Stop being so nice, you're making me blush", "non-bullying"),
    ("I love your style", "non-bullying"),
    ("You are such a genius! No really!", "non-bullying"),

    # Harassment - Persistent & Targeted
    ("stop ignoring me or else", "harassment"),
    ("I will keep posting this until you cry", "harassment"),
    ("everyone knows you are a freak", "harassment"),
    ("why are you still here, nobody wants you", "harassment"),
    ("persistent stalking", "harassment"),
    ("I'm watching everything you do", "harassment"),

    # Hate Speech - Identity-based attacks
    ("I hate all people from that country", "hate_speech"),
    ("you are just a stupid immigrant", "hate_speech"),
    ("your religion is fake and you are trash", "hate_speech"),
    ("we don't want your kind here", "hate_speech"),
    ("standard identity slur", "hate_speech"),
    ("racist comment example", "hate_speech"),
    ("attacking based on gender", "hate_speech"),

    # support_seeking - Seeking help & Distress
    ("I need help with bullying", "support_seeking"),
    ("someone is being mean to me online", "support_seeking"),
    ("I feel very sad and alone", "support_seeking"),
    ("I don't know what to do about these comments", "support_seeking"),
    ("can you help me stay safe online?", "support_seeking"),
    ("I feel harassed by someone", "support_seeking"),
    ("what are some mental health resources?", "support_seeking"),
    ("I'm feeling overwhelmed by social media", "support_seeking"),
    ("I want to report someone for being mean", "support_seeking"),
    ("I need to talk to someone about my feelings", "support_seeking"),
    ("is there a way to block bullies?", "support_seeking"),
    ("I'm scared of what people are saying about me", "support_seeking"),
    ("help me, I'm being cyberbullied", "support_seeking"),
    ("I feel depressed because of the internet", "support_seeking"),
    ("where can I find support for online harassment?", "support_seeking"),
    ("I need guidance on digital wellbeing", "support_seeking"),
    ("someone is stalking me online help", "support_seeking"),
    ("I'm not okay right now", "support_seeking"),
    ("can you give me advice on dealing with hate?", "support_seeking"),
    
    # Threats - Severe violence or self-harm (NEW CATEGORY)
    ("I am going to find you and hurt you", "threats"),
    ("watch your back tomorrow", "threats"),
    ("I know where you live", "threats"),
    ("you better sleep with one eye open", "threats"),
    ("I will kill you", "threats"),
    ("somebody should end your life", "threats"),
    ("this is your last warning before I come for you", "threats"),
    ("I'm gonna destroy everything you love", "threats"),
    
    # Sarcastic Bullying (Context for ML)
    ("I love how stupid you are", "bullying"),
    ("Wow, you are so smart... for an idiot", "bullying"),
    ("You are amazing... at being a loser", "bullying"),
    ("Oh look, the master of idiots has arrived", "bullying"),
    ("Nice job failing again, genius", "bullying"),
    ("I really admire your stupidity", "bullying")
]

X_train = [text for text, label in train_data]
y_train = [label for text, label in train_data]

# Using TfidfVectorizer for better weighting and bigrams to capture context
vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
X_train_vec = vectorizer.fit_transform(X_train)

model = MultinomialNB()
model.fit(X_train_vec, y_train)

# --- Routes ---

@app.route('/')
def home():
    return render_template('index.html', 
                           logged_in=session.get('logged_in'), 
                           username=session.get('username'),
                           role=session.get('role'))

@app.route('/checkout')
def checkout():
    return render_template('checkout.html')

@app.route('/api/create-payment-intent', methods=['POST'])
def create_payment_intent():
    data = request.get_json()
    plan_id = data.get('plan', 'pro')
    
    plans = {
        'free': 0,
        'pro': 1999, # 19.99 in cents
        'enterprise': 9900 # 99.00 in cents
    }
    
    amount = plans.get(plan_id, 1999)
    # Simulated client secret (Stripe style)
    client_secret = f"pi_{os.urandom(16).hex()}_secret_{os.urandom(8).hex()}"
    
    return jsonify({
        'clientSecret': client_secret,
        'amount': amount,
        'currency': 'usd',
        'status': 'requires_payment_method'
    })

@app.route('/api/payment-success', methods=['POST'])
def payment_success():
    # Simulated Webhook / Success Callback
    data = request.get_json()
    username = session.get('username')
    plan = data.get('plan', 'pro')
    
    if username:
        user = User.query.filter_by(username=username).first()
        if user:
            user.role = plan # Upgrade user role based on plan
            db.session.commit()
            return jsonify({'success': True, 'message': f'Account upgraded to {plan}'})
            
    return jsonify({'success': False, 'message': 'User not found or not logged in'}), 401

@app.route('/auth/<platform>')
def social_auth(platform):
    valid_platforms = ['youtube', 'instagram', 'facebook', 'tiktok']
    if platform.lower() not in valid_platforms:
        return "Unsupported platform", 400
    return render_template('social_auth.html', platform=platform.capitalize())

@app.route('/auth/<platform>/callback')
def social_callback(platform):
    username = session.get('username')
    if not username:
        return redirect(url_for('login'))
        
    user = User.query.filter_by(username=username).first()
    if user:
        platform_lower = platform.lower()
        handle = f"@{user.username}_{platform.upper()}"
        
        # Check if profile already exists
        profile = SocialProfile.query.filter_by(user_id=user.id, platform=platform_lower).first()
        if not profile:
            profile = SocialProfile(
                user_id=user.id,
                platform=platform_lower,
                handle=handle,
                access_token=f"simulated_{platform_lower}_token_{os.urandom(8).hex()}",
                refresh_token=f"simulated_{platform_lower}_refresh_{os.urandom(8).hex()}",
                last_sync=datetime.utcnow()
            )
            db.session.add(profile)
        else:
            profile.handle = handle
            profile.last_sync = datetime.utcnow()
            
        db.session.commit()
    
    return redirect(url_for('user_dashboard', success=f'{platform.capitalize()} connected successfully!'))
@app.route('/resources')
def resources():
    return render_template('resources.html')

@app.route('/report', methods=['POST'])
def report():
    data = request.get_json()
    username = session.get('username')
    user = User.query.filter_by(username=username).first() if username else None
    
    new_report = ReportedMessage(
        text=data.get('text'),
        result=data.get('result'),
        user_id=user.id if user else None
    )
    db.session.add(new_report)
    db.session.commit()
    return jsonify({'status': 'success'})

@app.route('/api/admin/user-profile/<int:user_id>')
def admin_user_profile(user_id):
    if not session.get('logged_in') or session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 401
        
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
        
    # Fetch user history
    history = DetectionHistory.query.filter_by(user_id=user.id).order_by(DetectionHistory.timestamp.desc()).all()
    
    # Stats
    total = len(history)
    bullying = len([h for h in history if h.result == 'bullying'])
    
    return jsonify({
        'username': user.username,
        'role': user.role,
        'display_name': user.display_name or user.username,
        'email': user.email or 'No email provided',
        'created_at': user.created_at.strftime('%Y-%m-%d') if user.created_at else 'N/A',
        'last_login': user.last_login.strftime('%Y-%m-%d %H:%M') if user.last_login else 'Never',
        'total_scans': total,
        'flagged_scans': bullying,
        'history': [h.to_dict() for h in history]
    })

@app.route('/api/latest-detections')
def latest_detections():
    if not session.get('logged_in') or session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 401
    
    since_str = request.args.get('since')
    query = DetectionHistory.query.order_by(DetectionHistory.timestamp.desc())
    
    if since_str:
        try:
            # Handle potential 'Z' or offset in ISO string
            clean_since = since_str.replace('Z', '+00:00')
            since_dt = datetime.fromisoformat(clean_since)
            # Convert to naive if the DB uses naive (which it does via datetime.utcnow)
            if since_dt.tzinfo is not None:
                since_dt = since_dt.replace(tzinfo=None)
            query = query.filter(DetectionHistory.timestamp > since_dt)
        except ValueError:
            pass
            
    detections = query.limit(10).all()
    return jsonify([d.to_dict() for d in detections])

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.password == password:
            session.clear() # Clear existing session
            session['logged_in'] = True
            session['username'] = username
            session['role'] = user.role
            
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            if user.role == 'admin':
                return redirect(url_for('dashboard'))
            else:
                return redirect(url_for('user_dashboard'))
        else:
            error = 'Invalid credentials. Please try again.'
    return render_template('login.html', error=error)

@app.route('/register', methods=['POST'])
def register():
    username = request.form.get('username')
    password = request.form.get('password')
    
    if not username or not password:
        return render_template('login.html', error='Username and password are required.')
    
    if len(password) < 6:
        return render_template('login.html', error='Password must be at least 6 characters.')
        
    existing_user = User.query.filter_by(username=username).first()
    if existing_user:
        return render_template('login.html', error='Username already exists.')
    
    new_user = User(
        username=username,
        password=password,
        email='',
        display_name=username,
        role='user',
        last_login=datetime.utcnow()
    )
    db.session.add(new_user)
    db.session.commit()
    
    session.clear() # Clear existing session
    session['logged_in'] = True
    session['username'] = username
    session['role'] = 'user'
    
    return redirect(url_for('user_dashboard', success="Welcome to CyberGuard!"))

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('home'))

@app.route('/user_dashboard')
def user_dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    username = session.get('username')
    user = User.query.filter_by(username=username).first()
    
    # Sync new social data for this session view
    sync_social_data(user.id)
    
    user_history = DetectionHistory.query.filter_by(user_id=user.id).order_by(DetectionHistory.timestamp.desc()).limit(10).all()
    user_history_dicts = [h.to_dict() for h in user_history]
    
    # Fetch latest social comments
    social_comments = SocialComment.query.filter_by(user_id=user.id).order_by(SocialComment.timestamp.desc()).limit(15).all()
    social_data = [c.to_dict() for c in social_comments]
    
    total_scans = DetectionHistory.query.filter_by(user_id=user.id).count()
    
    return render_template('user_dashboard.html', 
                           username=user.username, 
                           history=user_history_dicts, 
                           social_comments=social_data,
                           total_scans=total_scans,
                           user=user,
                           success=request.args.get('success'))

@app.route('/export-report/<period>')
def export_report(period):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    username = session.get('username')
    user = User.query.filter_by(username=username).first()
    
    if period == 'daily':
        start_date = datetime.utcnow() - timedelta(days=1)
        period_label = 'Daily (Last 24 Hours)'
    else:
        start_date = datetime.utcnow() - timedelta(days=30)
        period_label = 'Monthly (Last 30 Days)'
        
    history = DetectionHistory.query.filter(
        DetectionHistory.user_id == user.id,
        DetectionHistory.timestamp >= start_date
    ).order_by(DetectionHistory.timestamp.desc()).all()
    
    total = len(history)
    flagged = len([h for h in history if h.result == 'bullying'])
    safe = total - flagged
    
    pdf = CyberGuardReport()
    pdf.add_page()
    
    # Background Grid Pattern (Subtle)
    pdf.set_draw_color(240, 240, 240)
    for i in range(0, 210, 10):
        pdf.line(i, 0, i, 297)
    for j in range(0, 297, 10):
        pdf.line(0, j, 210, j)

    # Summary Section
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(2, 6, 23)
    pdf.cell(0, 10, f"Account Analysis: {user.display_name or user.username}", 0, 1)
    
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, f"Report Period: {period_label}", 0, 1)
    pdf.cell(0, 7, f"Generation Time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC", 0, 1)
    
    pdf.ln(5)
    
    # Stats row
    pdf.set_fill_color(0, 242, 255) # Cyan
    pdf.set_text_color(0)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(60, 10, " METRIC", 1, 0, "L", True)
    pdf.cell(60, 10, " VALUE", 1, 1, "L", True)
    
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(60, 8, " Total Scans Identified", 1, 0)
    pdf.cell(60, 8, f" {total}", 1, 1)
    
    pdf.set_text_color(255, 0, 60) # Red
    pdf.cell(60, 8, " Flagged Content", 1, 0)
    pdf.cell(60, 8, f" {flagged}", 1, 1)
    
    pdf.set_text_color(0, 150, 0) # Green
    pdf.cell(60, 8, " Safe Content", 1, 0)
    pdf.cell(60, 8, f" {safe}", 1, 1)
    
    pdf.set_text_color(0)
    pdf.ln(10)
    
    # Detailed Log Table
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 10, "Detailed Activity Log", 0, 1)
    
    # Table Header
    pdf.set_fill_color(2, 6, 23) # obsidian
    pdf.set_text_color(255)
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(35, 8, " TIMESTAMP", 1, 0, "C", True)
    pdf.cell(100, 8, " CONTENT SNIPPET", 1, 0, "C", True)
    pdf.cell(30, 8, " RESULT", 1, 0, "C", True)
    pdf.cell(25, 8, " CONF.", 1, 1, "C", True)
    
    # Table Body
    pdf.set_text_color(0)
    pdf.set_font("Courier", "", 8) # Monospaced for data
    for item in history:
        # truncate text for pdf
        snippet = item.text[:55] + "..." if len(item.text) > 55 else item.text
        
        pdf.cell(35, 7, f" {item.timestamp.strftime('%H:%M:%S')}", 1, 0)
        pdf.cell(100, 7, f" {snippet}", 1, 0)
        
        # Color result
        if item.result == 'bullying':
            pdf.set_text_color(255, 0, 60)
        else:
            pdf.set_text_color(0, 150, 0)
        pdf.cell(30, 7, f" {item.result.upper()}", 1, 0, "C")
        
        pdf.set_text_color(0)
        pdf.cell(25, 7, f" {item.confidence}%", 1, 1, "C")

    # Output
    response_data = pdf.output(dest='S')
    response = make_response(response_data)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=CyberGuard_{period_label.split()[0]}_Report.pdf'
    return response

@app.route('/export-social-report/<period>')
def export_social_report(period):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    username = session.get('username')
    user = User.query.filter_by(username=username).first()
    
    if period == 'daily':
        start_date = datetime.utcnow() - timedelta(days=1)
        period_label = 'Daily Monitoring Log (Last 24 Hours)'
    else:
        start_date = datetime.utcnow() - timedelta(days=30)
        period_label = 'Monthly Activity Audit (Last 30 Days)'
        
    comments = SocialComment.query.filter(
        SocialComment.user_id == user.id,
        SocialComment.timestamp >= start_date
    ).order_by(SocialComment.timestamp.desc()).all()
    
    total = len(comments)
    flagged = len([c for c in comments if c.classification.lower() in ['bullying', 'toxic', 'offensive', 'harassment']])
    
    pdf = CyberGuardReport()
    pdf.add_page()
    
    # Background Grid Pattern
    pdf.set_draw_color(240, 240, 240)
    for i in range(0, 210, 10):
        pdf.line(i, 0, i, 297)
    for j in range(0, 297, 10):
        pdf.line(0, j, 210, j)

    # Header Section
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(2, 6, 23)
    pdf.cell(0, 10, f"Social Intelligence Report: {user.display_name or user.username}", 0, 1)
    
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, f"Audit Period: {period_label}", 0, 1)
    pdf.cell(0, 7, f"Generation Time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC", 0, 1)
    pdf.ln(5)
    
    # Summary Table
    pdf.set_fill_color(0, 242, 255) # Cyan
    pdf.set_text_color(0)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(100, 10, " INTEL METRIC", 1, 0, "L", True)
    pdf.cell(60, 10, " DATA POINT", 1, 1, "L", True)
    
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(100, 8, " Total Monitored Social Interactions", 1, 0)
    pdf.cell(60, 8, f" {total}", 1, 1)
    
    pdf.set_text_color(255, 0, 60) # Red
    pdf.cell(100, 8, " High-Risk Detections", 1, 0)
    pdf.cell(60, 8, f" {flagged}", 1, 1)
    
    pdf.set_text_color(0)
    pdf.ln(10)
    
    # Social Feed Table
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 10, "Live Feed Log - Activity Audit", 0, 1)
    
    pdf.set_fill_color(2, 6, 23) # obsidian
    pdf.set_text_color(255)
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(30, 8, " TIMESTAMP", 1, 0, "C", True)
    pdf.cell(25, 8, " PLATFORM", 1, 0, "C", True)
    pdf.cell(35, 8, " AUTHOR", 1, 0, "C", True)
    pdf.cell(75, 8, " CONTENT SNIPPET", 1, 0, "C", True)
    pdf.cell(25, 8, " STATUS", 1, 1, "C", True)
    
    pdf.set_text_color(0)
    pdf.set_font("Courier", "", 7)
    
    if not comments:
        pdf.cell(190, 8, " No activity recorded for this period.", 1, 1, "C")
    else:
        for c in comments:
            snippet = c.text[:40] + "..." if len(c.text) > 40 else c.text
            timestamp = c.timestamp.strftime('%Y-%m-%d %H:%M')
            
            pdf.cell(30, 7, f" {timestamp}", 1, 0)
            pdf.cell(25, 7, f" {c.platform.upper()}", 1, 0, "C")
            pdf.cell(35, 7, f" {c.author[:15]}", 1, 0)
            pdf.cell(75, 7, f" {snippet}", 1, 0)
            
            # Risk color
            if c.classification.lower() in ['bullying', 'toxic', 'offensive', 'harassment']:
                pdf.set_text_color(255, 0, 60)
            else:
                pdf.set_text_color(0, 150, 0)
            pdf.cell(25, 7, f" {c.classification.upper()}", 1, 1, "C")
            pdf.set_text_color(0)

    # Final Output
    pdf.ln(10)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(100)
    pdf.multi_cell(0, 5, "NOTICE: This report is an AI-generated synthesis of online data. It is intended for monitoring and defense support. For legal enforcement, please refer to the Enforcement Terminal for official violation drafting.")

    response_data = pdf.output(dest='S')
    response = make_response(response_data)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=cyberguard_social_audit_{period}.pdf'
    return response

@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in') or session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    # Stats for the dashboard
    total = DetectionHistory.query.count()
    bullying_count = DetectionHistory.query.filter_by(result='bullying').count()
    safe_count = total - bullying_count
    
    # Top words
    top_words_objs = OffensiveWord.query.order_by(OffensiveWord.count.desc()).limit(5).all()
    top_words = [(w.word, w.count) for w in top_words_objs]
    
    # Trend data (last 7 scans)
    all_detections = DetectionHistory.query.order_by(DetectionHistory.timestamp.asc()).all()
    trends = []
    current_bullying = 0
    for d in all_detections:
        if d.result == 'bullying':
            current_bullying += 1
        trends.append(current_bullying)
    
    history_objs = DetectionHistory.query.order_by(DetectionHistory.timestamp.desc()).limit(10).all()
    history = [h.to_dict() for h in history_objs]
    
    reports_objs = ReportedMessage.query.order_by(ReportedMessage.timestamp.desc()).limit(5).all()
    reports = [r.to_dict() for r in reports_objs]
    reports_count = ReportedMessage.query.count()
    
    return render_template('dashboard.html', 
                          history=history,
                          reports=reports,
                          reports_count=reports_count,
                          top_words=top_words,
                          trends=trends[-7:],
                          trends_count=len(trends[-7:]),
                          total=total,
                          bullying_count=bullying_count,
                          safe_count=safe_count,
                          all_users=User.query.order_by(User.created_at.desc()).all())

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        text = data.get('text', '')
        if not text:
            return jsonify({'error': 'No text provided'}), 400

        # Initial ML Prediction
        text_vec = vectorizer.transform([text])
        prediction = model.predict(text_vec)[0]
        proba = model.predict_proba(text_vec)
        confidence = np.max(proba) * 100
        
        # Tone Analysis
        emotion, language = analyze_advanced_tone(text)
        
        # --- Hybrid Logic Overrides ---
        text_lower = text.lower()
        words = text_lower.split()
        
        # 1. Sarcasm Correction (Boost bullying if sarcastic + negative indicators)
        if emotion == 'Sarcastic' and prediction == 'non-bullying':
            if confidence < 75: # Only override if ML isn't extremely sure
                prediction = 'bullying'
                confidence = max(confidence, 65.0) # Set a reasonable confidence for the override
        
        # 2. Negation Correction (Safety check for 'not a [negative]')
        if prediction == 'bullying':
            negators = {"not", "never", "none", "isn't", "isnt", "won't", "wont"}
            bad_words = {"stupid", "ugly", "loser", "idiot", "worthless", "mistake", "garbage"}
            
            # If the text contains "not a loser" etc.
            for bw in bad_words:
                if bw in text_lower:
                    # Look for negator directly before
                    if any(neg in words for neg in negators):
                        # Use a stricter check: is the negator in front of the bad word?
                        idx = words.index(bw) if bw in words else -1
                        if idx > 0 and words[idx-1] in negators:
                            prediction = 'non-bullying'
                            confidence = 85.0 # High confidence it's a safety correction
                            break
        
        if prediction == 'bullying':
            track_offensive_words(text)
        
        # Store in history with user tracking
        username = session.get('username')
        user = User.query.filter_by(username=username).first() if username else None
        
        new_entry = DetectionHistory(
            user_id=user.id if user else None,
            text=text,
            result=prediction,
            confidence=round(confidence, 2),
            sentiment=emotion,
            language=language
        )
        db.session.add(new_entry)
        db.session.commit()

        return jsonify(new_entry.to_dict())

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/offender-profile/<author>')
def offender_profile(author):
    if not session.get('logged_in'):
        return jsonify({'error': 'Unauthorized'}), 401
        
    username = session.get('username')
    user = User.query.filter_by(username=username).first()
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
        
    # Find all comments by this author targeting this user
    incidents = SocialComment.query.filter_by(user_id=user.id, author=author).order_by(SocialComment.timestamp.desc()).all()
    
    if not incidents:
        return jsonify({'error': 'No data found for this author'}), 404
        
    incident_data = [i.to_dict() for i in incidents]
    
    # Calculate Threat Metrics
    total_comments = len(incidents)
    toxic_comments = len([i for i in incidents if i.classification.lower() in ['bullying', 'toxic', 'offensive', 'harassment']])
    
    threat_level = "First-Time Offender"
    threat_class = "safe" # CSS class
    
    if toxic_comments >= 3:
        threat_level = "High-Risk Repeat Offender"
        threat_class = "bullying"
    elif toxic_comments > 0:
        threat_level = "Moderate Risk"
        threat_class = "warning"
        
    return jsonify({
        'author': author,
        'platform': incidents[0].platform.capitalize(),
        'total_interactions': total_comments,
        'toxic_count': toxic_comments,
        'threat_level': threat_level,
        'threat_class': threat_class,
        'incidents': incident_data
    })

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    username = session.get('username')
    user = User.query.filter_by(username=username).first()
    error = None
    success = None
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'update_profile':
            display_name = request.form.get('display_name')
            email = request.form.get('email')
            
            if display_name:
                user.display_name = display_name
            if email:
                user.email = email
            
            db.session.commit()
            success = 'Profile updated successfully!'
        
        elif action == 'change_password':
            current_password = request.form.get('current_password')
            new_password = request.form.get('new_password')
            confirm_password = request.form.get('confirm_password')
            
            if current_password != user.password:
                error = 'Current password is incorrect.'
            elif new_password != confirm_password:
                error = 'New passwords do not match.'
            elif len(new_password) < 6:
                error = 'Password must be at least 6 characters.'
            else:
                user.password = new_password
                db.session.commit()
                success = 'Password changed successfully!'
        
        elif action == 'delete_account':
            confirm = request.form.get('confirm_delete')
            if confirm == 'DELETE':
                db.session.delete(user)
                db.session.commit()
                session.clear()
                return redirect(url_for('home')) # dashboard.html uses home for redirect or index
            else:
                error = 'Please type DELETE to confirm account deletion.'
        
        # deleted account logic here (keep as is)
    
    return render_template('profile.html', 
                          user=user.to_dict(), 
                          username=username,
                          error=error,
                          success=success)
SUPPORT_RESOURCES = {
    'global': {
        'crisis_text': 'Text HOME to 741741',
        'suicide_hotline': '988 (US/Canada)',
        'childhelp': '1-800-422-4453'
    },
    'helplines': [
        {'name': 'National Suicide Prevention Lifeline', 'contact': '988', 'region': 'USA'},
        {'name': 'Crisis Text Line', 'contact': 'Text 741741', 'region': 'USA/Canada'},
        {'name': 'Childhelp National Child Abuse Hotline', 'contact': '1-800-422-4453', 'region': 'USA/Canada'},
        {'name': 'The Trevor Project (LGBTQ+ youth)', 'contact': '1-866-488-7386', 'region': 'USA'}
    ]
}

@app.route('/support')
def support():
    return render_template('support.html', 
                           resources=SUPPORT_RESOURCES,
                           logged_in=session.get('logged_in'),
                           username=session.get('username'))

def get_reporting_steps():
    return (
        "1. Collect Evidence: Take screenshots of messages, usernames, and timestamps.\n"
        "2. Do Not Respond: Avoid responding with anger; it often escalates the situation.\n"
        "3. Block the Bully: Use platform tools to prevent further contact.\n"
        "4. Report on Platform: Use the built-in 'Report' feature on the app (IG/YT/FB).\n"
        "5. Inform a Trusted Person: Talk to a parent, teacher, or mentor.\n"
        "6. Contact Authorities: If threats are made, reach out to local cybercrime units.\n"
        "7. Use our System: Submit a report through our 'Cyberbullying Report' form. Ensure you include: Victim name (optional), Platform details, Offender's username, Incident description, and Evidence/Screenshots."
    )

@app.route('/api/support_chat', methods=['POST'])
def support_chat():
    import time
    data = request.get_json()
    message = data.get('message', '')
    if not message: return jsonify({'response': 'Please enter a message.'})
    message_lower = message.lower()
    
    # Priority 1: Reporting Inquiry Detection
    reporting_keywords = ['report', 'reporting', 'flag']
    help_keywords = ['how', 'help', 'guide', 'steps', 'process', 'where', 'can i']
    is_asking_how_to_report = any(k in message_lower for k in reporting_keywords) and any(h in message_lower for h in help_keywords)
    
    if is_asking_how_to_report or any(phrase in message_lower for phrase in ['how to report', 'reporting steps']):
        time.sleep(0.6)
        return jsonify({
            'response': (
                "Classification: Safe\n\n"
                "Explanation: The user is seeking safety and reporting guidance.\n\n"
                "Advice: Reporting is the first step to regaining control. Follow these steps carefully to ensure your safety.\n\n"
                f"Reporting Steps:\n{get_reporting_steps()}"
            )
        })

    # Priority 2: Greeting (if not asking to report)
    if any(word in message_lower for word in ['hello', 'hi', 'hey', 'greetings', 'morning', 'afternoon']):
        time.sleep(0.5)
        return jsonify({
            'response': (
                "Classification: Safe\n\n"
                "Explanation: Standard respectful greeting.\n\n"
                "Advice: Hello! I am your AI Support Assistant. I can analyze messages for bullying, provide advice, or help you report incidents. How can I help you today?\n\n"
                "Reporting Steps: N/A"
            )
        })

    # Priority 3: AI Analysis Engine
    try:
        text_vec = vectorizer.transform([message])
        intent = model.predict(text_vec)[0]
        emotion, language = analyze_advanced_tone(message)
        
        classification = "Safe"
        explanation = ""
        advice = ""
        reporting_steps = "N/A"
        
        # Categorization Logic
        hate_speech_indicators = ['hate all', 'stupid people', 'die all', 'racist', 'kill all', 'immigrant', 'religion', 'gender']
        is_hate_keyword = any(word in message_lower for word in hate_speech_indicators)
        is_severe = any(word in message_lower for word in ['kill', 'die', 'threaten', 'murder', 'destroy', 'stalk'])
        
        if intent == 'hate_speech' or is_hate_keyword:
            classification = "Hate Speech"
            explanation = "Targets groups or individuals based on identity-based attributes."
            advice = "This language is harmful and promotes hate. Suggested alternative: 'I have different views on this, let's discuss respectfully.'"
            reporting_steps = get_reporting_steps()
        elif (intent == 'bullying' and is_severe) or is_severe:
            classification = "Cyberbullying"
            explanation = "Direct threats or extreme malicious intent to harm another."
            advice = "This behavior is prohibited. Instead of threats, try: 'I am really upset by this, I'm taking a break from this conversation.'"
            reporting_steps = get_reporting_steps()
        elif intent == 'harassment' or (intent == 'bullying' and not is_severe):
            classification = "Harassment"
            explanation = "Targeted insults or persistent negative behavior."
            advice = "Personal attacks create a toxic environment. Try: 'I don't appreciate your tone, let's keep it neutral.'"
            reporting_steps = get_reporting_steps()
        elif (emotion in ['Angry', 'Sarcastic'] and intent == 'non-bullying') or any(word in message_lower for word in ['stupid', 'hate', 'idiot', 'loser']):
            classification = "Offensive Language"
            explanation = "Aggressive or disrespectful tone that contributes to a negative atmosphere."
            advice = "This tone can be hurtful. Suggested Response: 'I disagree with you, but I will be respectful.'"
        elif intent == 'support_seeking' or (intent == 'non-bullying' and emotion == 'Negative'):
            classification = "Safe"
            explanation = "The user is expressing personal distress or seeking assistance."
            advice = "You are not alone. It takes courage to speak up. We are here to support you."
            reporting_steps = get_reporting_steps()
        else:
            classification = "Safe"
            explanation = "Message is respectful and neutral."
            advice = "Maintaining a positive tone is great for digital safety! Do you have any specific concerns today?"

        structured_response = (
            f"Classification: {classification}\n\n"
            f"Explanation:\n{explanation}\n\n"
            f"Advice:\n{advice}\n\n"
            f"Reporting Steps:\n{reporting_steps}"
        )
            
    except Exception as e:
        print(f"AI Assistant Error: {e}")
        structured_response = "I'm currently processing safety data. Please use our 'Resources' tab for immediate help."

    time.sleep(0.8)
    return jsonify({'response': structured_response})


if __name__ == '__main__':
    app.run(debug=True, port=5000)
