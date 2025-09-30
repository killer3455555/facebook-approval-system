from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import os
import json
import uuid
from datetime import datetime
import hashlib
import secrets

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'admin-secret-key-change-in-production')

# Configuration
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')  # Change in production
KEYS_FILE = 'keys.json'

def load_keys():
    """Load keys from JSON file"""
    if not os.path.exists(KEYS_FILE):
        return {}
    try:
        with open(KEYS_FILE, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return {}

def save_keys(keys):
    """Save keys to JSON file"""
    try:
        with open(KEYS_FILE, 'w') as f:
            json.dump(keys, f, indent=4)
        return True
    except Exception as e:
        print(f"Error saving keys: {e}")
        return False

def generate_unique_key():
    """Generate a unique access key"""
    return str(uuid.uuid4())

def generate_secure_key():
    """Generate a more secure access key"""
    return secrets.token_urlsafe(32)

def hash_password(password):
    """Hash password for security"""
    return hashlib.sha256(password.encode()).hexdigest()

@app.route('/')
def index():
    """Home page - redirect to admin login"""
    return redirect(url_for('admin_login'))

@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    """Admin login page"""
    if request.method == 'POST':
        password = request.form.get('password', '')
        
        if password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            session['admin_login_time'] = datetime.now().isoformat()
            flash('Successfully logged in as admin', 'success')
            return redirect(url_for('manage_keys'))
        else:
            flash('Invalid password', 'error')
    
    return render_template('admin_login.html')

@app.route('/manage', methods=['GET', 'POST'])
def manage_keys():
    """Admin dashboard for managing keys"""
    if not session.get('admin_logged_in'):
        flash('Please login as admin first', 'error')
        return redirect(url_for('admin_login'))

    keys = load_keys()
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'generate_key':
            username = request.form.get('username', '').strip()
            email = request.form.get('email', '').strip()
            key_type = request.form.get('key_type', 'standard')
            
            if not username:
                flash('Username is required', 'error')
            else:
                if key_type == 'secure':
                    new_key = generate_secure_key()
                else:
                    new_key = generate_unique_key()
                    
                keys[new_key] = {
                    'username': username,
                    'email': email,
                    'status': 'pending',
                    'key_type': key_type,
                    'created_at': datetime.now().isoformat(),
                    'approved_at': None,
                    'last_used': None,
                    'usage_count': 0
                }
                
                if save_keys(keys):
                    flash(f'New {key_type} key generated for {username}: {new_key}', 'success')
                else:
                    flash('Error saving key', 'error')
        
        elif action == 'approve_key':
            key_to_approve = request.form.get('key', '').strip()
            
            if key_to_approve in keys:
                keys[key_to_approve]['status'] = 'approved'
                keys[key_to_approve]['approved_at'] = datetime.now().isoformat()
                
                if save_keys(keys):
                    username = keys[key_to_approve]['username']
                    flash(f'Key approved for {username}', 'success')
                else:
                    flash('Error approving key', 'error')
            else:
                flash('Key not found', 'error')
        
        elif action == 'reject_key':
            key_to_reject = request.form.get('key', '').strip()
            
            if key_to_reject in keys:
                keys[key_to_reject]['status'] = 'rejected'
                keys[key_to_reject]['rejected_at'] = datetime.now().isoformat()
                
                if save_keys(keys):
                    username = keys[key_to_reject]['username']
                    flash(f'Key rejected for {username}', 'warning')
                else:
                    flash('Error rejecting key', 'error')
            else:
                flash('Key not found', 'error')
        
        elif action == 'delete_key':
            key_to_delete = request.form.get('key', '').strip()
            
            if key_to_delete in keys:
                username = keys[key_to_delete]['username']
                del keys[key_to_delete]
                
                if save_keys(keys):
                    flash(f'Key deleted for {username}', 'info')
                else:
                    flash('Error deleting key', 'error')
            else:
                flash('Key not found', 'error')
        
        elif action == 'bulk_approve':
            pending_keys = [k for k, v in keys.items() if v['status'] == 'pending']
            approved_count = 0
            
            for key in pending_keys:
                keys[key]['status'] = 'approved'
                keys[key]['approved_at'] = datetime.now().isoformat()
                approved_count += 1
            
            if save_keys(keys):
                flash(f'Bulk approved {approved_count} keys', 'success')
            else:
                flash('Error in bulk approval', 'error')
        
        elif action == 'bulk_reject':
            pending_keys = [k for k, v in keys.items() if v['status'] == 'pending']
            rejected_count = 0
            
            for key in pending_keys:
                keys[key]['status'] = 'rejected'
                keys[key]['rejected_at'] = datetime.now().isoformat()
                rejected_count += 1
            
            if save_keys(keys):
                flash(f'Bulk rejected {rejected_count} keys', 'warning')
            else:
                flash('Error in bulk rejection', 'error')
        
        elif action == 'reset_usage':
            key_to_reset = request.form.get('key', '').strip()
            
            if key_to_reset in keys:
                keys[key_to_reset]['usage_count'] = 0
                keys[key_to_reset]['last_used'] = None
                
                if save_keys(keys):
                    username = keys[key_to_reset]['username']
                    flash(f'Usage reset for {username}', 'info')
                else:
                    flash('Error resetting usage', 'error')
            else:
                flash('Key not found', 'error')
        
        return redirect(url_for('manage_keys'))

    # Statistics
    stats = {
        'total': len(keys),
        'pending': len([k for k, v in keys.items() if v['status'] == 'pending']),
        'approved': len([k for k, v in keys.items() if v['status'] == 'approved']),
        'rejected': len([k for k, v in keys.items() if v['status'] == 'rejected']),
        'active_today': len([k for k, v in keys.items() if v.get('last_used') and 
                           datetime.fromisoformat(v['last_used']).date() == datetime.now().date()])
    }

    # Sort keys by creation date (newest first)
    sorted_keys = dict(sorted(keys.items(), 
                             key=lambda x: x[1].get('created_at', ''), 
                             reverse=True))

    return render_template('manage_keys.html', keys=sorted_keys, stats=stats)

@app.route('/check_key', methods=['POST'])
def check_key():
    """API endpoint for main app to verify keys"""
    try:
        data = request.get_json()
        if not data or 'key' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Key is required'
            }), 400
        
        key = data['key'].strip()
        keys = load_keys()
        
        if key in keys:
            key_data = keys[key]
            
            if key_data['status'] == 'approved':
                # Update last used timestamp and usage count
                keys[key]['last_used'] = datetime.now().isoformat()
                keys[key]['usage_count'] = keys[key].get('usage_count', 0) + 1
                save_keys(keys)
                
                return jsonify({
                    'status': 'approved',
                    'username': key_data['username'],
                    'email': key_data.get('email', ''),
                    'key_type': key_data.get('key_type', 'standard'),
                    'message': 'Key is valid and approved'
                })
            
            elif key_data['status'] == 'pending':
                return jsonify({
                    'status': 'pending',
                    'message': 'Your key is pending approval. Please contact admin.'
                }), 403
            
            elif key_data['status'] == 'rejected':
                return jsonify({
                    'status': 'rejected',
                    'message': 'Your key has been rejected. Please contact admin.'
                }), 403
        
        return jsonify({
            'status': 'invalid',
            'message': 'Invalid key'
        }), 404
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Server error: {str(e)}'
        }), 500

@app.route('/api/stats')
def api_stats():
    """API endpoint for statistics"""
    if not session.get('admin_logged_in'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    keys = load_keys()
    stats = {
        'total_keys': len(keys),
        'pending_keys': len([k for k, v in keys.items() if v['status'] == 'pending']),
        'approved_keys': len([k for k, v in keys.items() if v['status'] == 'approved']),
        'rejected_keys': len([k for k, v in keys.items() if v['status'] == 'rejected']),
        'active_today': len([k for k, v in keys.items() if v.get('last_used') and 
                           datetime.fromisoformat(v['last_used']).date() == datetime.now().date()]),
        'recent_activity': []
    }
    
    # Get recent activity (last 10 keys)
    sorted_keys = sorted(keys.items(), key=lambda x: x[1].get('created_at', ''), reverse=True)
    for key, data in sorted_keys[:10]:
        stats['recent_activity'].append({
            'username': data['username'],
            'status': data['status'],
            'created_at': data.get('created_at', ''),
            'key_preview': key[:8] + '...',
            'usage_count': data.get('usage_count', 0)
        })
    
    return jsonify(stats)

@app.route('/export_keys')
def export_keys():
    """Export keys to JSON file"""
    if not session.get('admin_logged_in'):
        flash('Please login as admin first', 'error')
        return redirect(url_for('admin_login'))
    
    keys = load_keys()
    
    # Create export data with timestamp
    export_data = {
        'export_timestamp': datetime.now().isoformat(),
        'total_keys': len(keys),
        'keys': keys
    }
    
    from flask import Response
    import json
    
    response = Response(
        json.dumps(export_data, indent=4),
        mimetype='application/json',
        headers={'Content-Disposition': f'attachment; filename=keys_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'}
    )
    
    return response

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'approval-system-enhanced',
        'timestamp': datetime.now().isoformat(),
        'version': '2.0.0',
        'features': ['key_generation', 'approval_management', 'usage_tracking', 'bulk_operations']
    })

@app.route('/admin_logout')
def admin_logout():
    """Admin logout"""
    session.clear()
    flash('Successfully logged out', 'info')
    return redirect(url_for('admin_login'))

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    app.run(host='0.0.0.0', port=port, debug=False)
