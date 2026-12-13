import os, sqlite3
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from authlib.integrations.flask_client import OAuth
from analyzer import analyze_request

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, 'briefready.db')
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-only-change-this-before-deploying')
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = os.environ.get('COOKIE_SECURE', '0') == '1'

def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.executescript('''
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password_hash TEXT, provider TEXT DEFAULT 'local', created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, title TEXT NOT NULL, original_request TEXT NOT NULL, brief TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Draft', created_at TEXT NOT NULL, updated_at TEXT NOT NULL, FOREIGN KEY(user_id) REFERENCES users(id));
        CREATE TABLE IF NOT EXISTS versions(id INTEGER PRIMARY KEY, project_id INTEGER NOT NULL, brief TEXT NOT NULL, created_at TEXT NOT NULL, FOREIGN KEY(project_id) REFERENCES projects(id));
        CREATE TABLE IF NOT EXISTS comments(id INTEGER PRIMARY KEY, project_id INTEGER NOT NULL, user_id INTEGER NOT NULL, comment TEXT NOT NULL, created_at TEXT NOT NULL, FOREIGN KEY(project_id) REFERENCES projects(id), FOREIGN KEY(user_id) REFERENCES users(id));
        ''')
init_db()

def env_value(name):
    # Trim accidental spaces/newlines copied into Render environment values.
    return (os.environ.get(name) or '').strip()

GOOGLE_CLIENT_ID = env_value('GOOGLE_CLIENT_ID')
GOOGLE_CLIENT_SECRET = env_value('GOOGLE_CLIENT_SECRET')
MICROSOFT_CLIENT_ID = env_value('MICROSOFT_CLIENT_ID')
MICROSOFT_CLIENT_SECRET = env_value('MICROSOFT_CLIENT_SECRET')

oauth = OAuth(app)
if GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET:
    oauth.register(
        name='google',
        client_id=GOOGLE_CLIENT_ID,
        client_secret=GOOGLE_CLIENT_SECRET,
        server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
        client_kwargs={'scope': 'openid email profile'}
    )
if MICROSOFT_CLIENT_ID and MICROSOFT_CLIENT_SECRET:
    oauth.register(
        name='microsoft',
        client_id=MICROSOFT_CLIENT_ID,
        client_secret=MICROSOFT_CLIENT_SECRET,
        authorize_url='https://login.microsoftonline.com/common/oauth2/v2.0/authorize',
        access_token_url='https://login.microsoftonline.com/common/oauth2/v2.0/token',
        client_kwargs={'scope': 'openid email profile User.Read'}
    )

def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get('user_id'):
            return redirect(url_for('login'))
        return fn(*args, **kwargs)
    return wrapped

def current_user():
    if not session.get('user_id'): return None
    with db() as con: return con.execute('SELECT id,name,email FROM users WHERE id=?',(session['user_id'],)).fetchone()

@app.get('/')
def home(): return redirect(url_for('dashboard') if session.get('user_id') else url_for('login'))

@app.route('/signup', methods=['GET','POST'])
def signup():
    if request.method == 'POST':
        name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower(); password=request.form.get('password','')
        if not name or len(name)>80 or '@' not in email or len(password)<8:
            flash('Enter your name, a valid email, and a password with at least 8 characters.','error'); return render_template('auth.html', mode='signup')
        try:
            with db() as con:
                cur=con.execute('INSERT INTO users(name,email,password_hash,created_at) VALUES(?,?,?,?)',(name,email,generate_password_hash(password),datetime.utcnow().isoformat()))
                session['user_id']=cur.lastrowid
            return redirect(url_for('dashboard'))
        except sqlite3.IntegrityError:
            flash('An account with this email already exists. Please log in.','error')
    return render_template('auth.html', mode='signup')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email=request.form.get('email','').strip().lower(); password=request.form.get('password','')
        with db() as con: user=con.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone()
        if user and user['password_hash'] and check_password_hash(user['password_hash'],password):
            session.clear(); session['user_id']=user['id']; return redirect(url_for('dashboard'))
        flash('Email or password is incorrect.','error')
    return render_template('auth.html', mode='login')

@app.get('/oauth/<provider>')
def oauth_login(provider):
    configured = (
        provider == 'google' and GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET
    ) or (
        provider == 'microsoft' and MICROSOFT_CLIENT_ID and MICROSOFT_CLIENT_SECRET
    )
    if provider not in ('google', 'microsoft') or not configured:
        flash(f'{provider.title()} sign-in is not configured yet. Add the provider credentials in your environment settings.','error'); return redirect(url_for('login'))
    client=oauth.create_client(provider)
    callback=url_for('oauth_callback',provider=provider,_external=True)
    return client.authorize_redirect(callback)

@app.get('/oauth/<provider>/callback')
def oauth_callback(provider):
    client=oauth.create_client(provider)
    token=client.authorize_access_token()
    info=token.get('userinfo')
    if not info and provider=='microsoft': info=client.get('https://graph.microsoft.com/oidc/userinfo').json()
    if not info: flash('Could not retrieve your account profile.','error'); return redirect(url_for('login'))
    email=(info.get('email') or info.get('preferred_username') or '').lower(); name=info.get('name') or email.split('@')[0]
    if not email: flash('The provider did not return an email address.','error'); return redirect(url_for('login'))
    with db() as con:
        user=con.execute('SELECT id FROM users WHERE email=?',(email,)).fetchone()
        if user: uid=user['id']
        else: uid=con.execute('INSERT INTO users(name,email,provider,created_at) VALUES(?,?,?,?)',(name,email,provider,datetime.utcnow().isoformat())).lastrowid
    session.clear(); session['user_id']=uid
    return redirect(url_for('dashboard'))

@app.get('/logout')
def logout(): session.clear(); return redirect(url_for('login'))

@app.get('/dashboard')
@login_required
def dashboard():
    with db() as con: projects=con.execute('SELECT * FROM projects WHERE user_id=? ORDER BY updated_at DESC',(session['user_id'],)).fetchall()
    return render_template('dashboard.html', user=current_user(), projects=projects)

@app.get('/workspace')
@login_required
def workspace(): return render_template('index.html', user=current_user())

@app.post('/api/analyze')
@login_required
def analyze():
    data=request.get_json(silent=True) or {}; message=(data.get('request') or '').strip()
    if len(message)<12: return jsonify({'error':'Please paste a project request with at least 12 characters.'}),400
    if len(message)>12000: return jsonify({'error':'Please keep the request under 12,000 characters.'}),400
    result=analyze_request(message)
    result['notice'] += ' Evidence is shown from the original text; a human must approve the final scope.'
    return jsonify(result)

@app.post('/api/projects')
@login_required
def save_project():
    data=request.get_json(silent=True) or {}; title=(data.get('title') or 'Untitled project').strip()[:120]; original=(data.get('original_request') or '').strip(); brief=(data.get('brief') or '').strip()
    if not original or not brief: return jsonify({'error':'Analyze a request and prepare a brief before saving.'}),400
    now=datetime.utcnow().isoformat()
    with db() as con:
        cur=con.execute('INSERT INTO projects(user_id,title,original_request,brief,status,created_at,updated_at) VALUES(?,?,?,?,?,?,?)',(session['user_id'],title,original,brief,'Draft',now,now)); pid=cur.lastrowid
        con.execute('INSERT INTO versions(project_id,brief,created_at) VALUES(?,?,?)',(pid,brief,now))
    return jsonify({'ok':True,'project_id':pid,'url':url_for('project_detail',project_id=pid)})

@app.get('/project/<int:project_id>')
@login_required
def project_detail(project_id):
    with db() as con:
        project=con.execute('SELECT * FROM projects WHERE id=? AND user_id=?',(project_id,session['user_id'])).fetchone()
        if not project: return 'Project not found',404
        versions=con.execute('SELECT * FROM versions WHERE project_id=? ORDER BY id DESC',(project_id,)).fetchall()
        comments=con.execute('SELECT c.*,u.name FROM comments c JOIN users u ON u.id=c.user_id WHERE c.project_id=? ORDER BY c.id DESC',(project_id,)).fetchall()
    return render_template('project.html',user=current_user(),project=project,versions=versions,comments=comments)

@app.post('/project/<int:project_id>/comment')
@login_required
def add_comment(project_id):
    comment=request.form.get('comment','').strip()
    with db() as con:
        owned=con.execute('SELECT id FROM projects WHERE id=? AND user_id=?',(project_id,session['user_id'])).fetchone()
        if not owned: return 'Project not found',404
        if comment: con.execute('INSERT INTO comments(project_id,user_id,comment,created_at) VALUES(?,?,?,?)',(project_id,session['user_id'],comment[:2000],datetime.utcnow().isoformat()))
    return redirect(url_for('project_detail',project_id=project_id))

@app.post('/project/<int:project_id>/status')
@login_required
def update_status(project_id):
    status=request.form.get('status','Draft')
    if status not in ('Draft','Awaiting client','Approved','Changes requested'): status='Draft'
    with db() as con:
        con.execute('UPDATE projects SET status=?,updated_at=? WHERE id=? AND user_id=?',(status,datetime.utcnow().isoformat(),project_id,session['user_id']))
    return redirect(url_for('project_detail',project_id=project_id))

@app.post('/project/<int:project_id>/version')
@login_required
def save_version(project_id):
    brief=request.form.get('brief','').strip(); now=datetime.utcnow().isoformat()
    with db() as con:
        project=con.execute('SELECT id FROM projects WHERE id=? AND user_id=?',(project_id,session['user_id'])).fetchone()
        if not project: return 'Project not found',404
        if brief:
            con.execute('INSERT INTO versions(project_id,brief,created_at) VALUES(?,?,?)',(project_id,brief,now))
            con.execute('UPDATE projects SET brief=?,updated_at=? WHERE id=?',(brief,now,project_id))
    return redirect(url_for('project_detail',project_id=project_id))

@app.get('/oauth-status')
def oauth_status():
    # Safe diagnostic: reports presence only; never exposes credential values.
    return jsonify({
        'google_configured': bool(GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET),
        'microsoft_configured': bool(MICROSOFT_CLIENT_ID and MICROSOFT_CLIENT_SECRET)
    })

@app.get('/health')
def health(): return jsonify({'status':'ok','app':'BriefReady'})

if __name__=='__main__': app.run(host='0.0.0.0',port=int(os.environ.get('PORT',5000)),debug=False)
