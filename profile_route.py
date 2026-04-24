@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    username = session.get('username')
    user = users.get(username)
    error = None
    success = None
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'update_profile':
            display_name = request.form.get('display_name')
            email = request.form.get('email')
            
            if display_name:
                users[username]['display_name'] = display_name
            if email:
                users[username]['email'] = email
            
            success = 'Profile updated successfully!'
        
        elif action == 'change_password':
            current_password = request.form.get('current_password')
            new_password = request.form.get('new_password')
            confirm_password = request.form.get('confirm_password')
            
            if current_password != user['password']:
                error = 'Current password is incorrect.'
            elif new_password != confirm_password:
                error = 'New passwords do not match.'
            elif len(new_password) < 6:
                error = 'Password must be at least 6 characters.'
            else:
                users[username]['password'] = new_password
                success = 'Password changed successfully!'
        
        elif action == 'delete_account':
            confirm = request.form.get('confirm_delete')
            if confirm == 'DELETE':
                del users[username]
                session.clear()
                return redirect(url_for('index'))
            else:
                error = 'Please type DELETE to confirm account deletion.'
    
    return render_template('profile.html', 
                          user=user, 
                          username=username,
                          error=error,
                          success=success)
