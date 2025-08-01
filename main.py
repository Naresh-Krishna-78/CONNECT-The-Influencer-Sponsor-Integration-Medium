from flask import Flask, render_template, request, redirect, session, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from datetime import date
from functools import wraps
import os
app=Flask(__name__)
load_dotenv()
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('SQLALCHEMY_DATABASE_URI')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = os.getenv('SQLALCHEMY_TRACK_MODIFICATIONS')
db = SQLAlchemy(app)

class Sponsor(db.Model):
    id = db.Column(db.String, primary_key=True)
    company_name = db.Column(db.String(32), unique=False, nullable=False)
    description = db.Column(db.String(250), unique=False, nullable=True)
    industry = db.Column(db.String(32), unique=False, nullable=False)
    passhash = db.Column(db.String(256), nullable=False)
    flaged=db.Column(db.Boolean,nullable=True)
    profile=db.Column(db.String,nullable=True)
    campaign = db.relationship('Campaign', backref='sponsor', lazy=True, cascade='all, delete-orphan')

class Admin(db.Model):
    id = db.Column(db.String, primary_key=True)
    passhash = db.Column(db.String(256), nullable=False)

class Influencer(db.Model):
    id = db.Column(db.String, primary_key=True)
    name = db.Column(db.String(32),nullable=False)
    platform = db.Column(db.String(10), nullable=True)
    passhash = db.Column(db.String(256), nullable=False)
    reach = db.Column(db.Integer, nullable=False)
    category = db.Column(db.String(50), nullable=True)
    rating = db.Column(db.Float, nullable=True)
    flaged=db.Column(db.Boolean,nullable=True)
    no_rating = db.Column(db.Float, nullable=True)
    profile=db.Column(db.String,nullable=True)
    
class Ad(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    campaign_id = db.Column(db.String, db.ForeignKey('campaign.id'), nullable=False)
    influencer_id = db.Column(db.String, db.ForeignKey('influencer.id'), nullable=False)
    sponsor_id = db.Column(db.String, db.ForeignKey('sponsor.id'), nullable=False)
    influencer_name = db.Column(db.String, db.ForeignKey('influencer.name'), nullable=False)
    sponsor_name = db.Column(db.String, db.ForeignKey('sponsor.company_name'), nullable=False)
    ad_progress=db.Column(db.Integer,nullable=False)
    ad_goal=db.Column(db.String,nullable=False)
    request=db.Column(db.String,nullable=False)
    request_owner=db.Column(db.String,nullable=False)
    payment_promised = db.Column(db.Integer, nullable=False)
    status = db.Column(db.Integer, nullable=False)
    edited=db.Column(db.String,nullable=True)
    delete=db.Column(db.String,nullable=True)
    contract = db.relationship('Contract', backref='campaign', lazy=True, cascade='all, delete-orphan')
    message = db.relationship('Message',backref='ad',lazy=True,cascade='all,delete-orphan')

    
class Campaign(db.Model):
    company_name = db.Column(db.String, db.ForeignKey('sponsor.company_name'), nullable=False)
    product_name = db.Column(db.String,nullable=False)
    product_category=db.Column(db.String,nullable=False)
    id = db.Column(db.String, primary_key=True)
    description = db.Column(db.String(300), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    budget = db.Column(db.Integer, nullable=True)
    goals = db.Column(db.String, nullable=False)
    visibility= db.Column(db.String,nullable=True)
    company_id=db.Column(db.String,nullable=False)
    campaign_progress=db.Column(db.Integer,nullable=False)
    campaign_status=db.Column(db.String,nullable=False)

    ad = db.relationship('Ad', backref='campaign', lazy=True, cascade='all, delete-orphan')

class Message(db.Model):
    ad_id=db.Column(db.String, db.ForeignKey('ad.id'), nullable=True)
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    message_date = db.Column(db.DateTime, nullable=False)
    sender_id = db.Column(db.String, nullable=False)
    receiver_id = db.Column(db.String, nullable=False)
    message_owner=db.Column(db.String,nullable=False)
    message_content=db.Column(db.String,nullable=False)

class Contract(db.Model):
    ad_id=db.Column(db.String, db.ForeignKey('ad.id'), nullable=False)
    campaign_id=db.Column(db.String, db.ForeignKey('campaign.id'), nullable=True)
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    influencer_id = db.Column(db.String, db.ForeignKey('influencer.id'), nullable=False)
    sponsor_id = db.Column(db.String, db.ForeignKey('sponsor.id'), nullable=False)
    ad_salary=db.Column(db.String,nullable=False)
    ad_description=db.Column(db.String,nullable=True)
    edited=db.Column(db.String,nullable=True)

with app.app_context():
    db.create_all()

def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if 'id' not in session:
            flash("You need to login first")
            return redirect(url_for('user'))
        
        user1 = Sponsor.query.filter_by(id=session['id']).first()
        user2 = Influencer.query.filter_by(id=session['id']).first()

        if not user1 and not user2:
            if session['id'] == 'admin':
                return func(*args, **kwargs)
            else:
                session.pop('id')
                return redirect(url_for('landing'))
        return func(*args, **kwargs)
    return wrapper

def admin_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if 'id' not in session:
            flash("You need to login first")
            return redirect(url_for('landing'))
        
        user = Admin.query.filter_by(id=session['id']).first()
        if not user:
            flash("You are not authorized to visit this page")
            return redirect(url_for('landing'))
        
        return func(*args, **kwargs)
    return wrapper


@app.route('/')
def landing():
    return render_template('user.html')

@app.route('/about_us')
def about_us():
    admin=Admin.query.first()
    return render_template('about_us.html',admin=admin)

@app.route('/admin_dashboard')
@admin_required
def admin_dashboard():
    campaign=Campaign.query.all()
    sponsor=Sponsor.query.all()
    influencer=Influencer.query.all()
    return render_template('admin_dashboard.html',campaign=campaign,sponsor=sponsor,influencer=influencer)

@app.route('/sponsor_register')
def sponsor_register():
    return render_template('sponsor_register.html')

@app.route('/influencer_register')
def influencer_register():
    return render_template('influencer_register.html')

@app.route('/influencer_register', methods=['POST'])
def influencer_register_post():
    name = request.form.get('name')
    id = request.form.get('user_id')
    platform = request.form.get('platform')
    reach = request.form.get('reach')
    category = request.form.get('category')
    password = request.form.get('password')
    confirm = request.form.get('npassword')
    
    if not id or not password or not confirm:
        flash("Please fill all the mandatory fields")
        return redirect(url_for('influencer_register'))

    if  not password == confirm:
        flash("Confirm and Password are not same")
        return redirect(url_for('influencer_register'))
    
    user1 = Influencer.query.filter_by(id=id).first()
    user2 = Sponsor.query.filter_by(id=id).first()
    if user1 or user2 or id=='admin':
        flash("Please choose another username, selected username is taken")
        return redirect(url_for('influencer_register'))

    passhash = generate_password_hash(password)

    user = Influencer(name=name, id=id, passhash=passhash,platform=platform,reach=reach,category=category,rating='0',no_rating='0',flaged=False,profile='pixel-art')
    db.session.add(user)
    db.session.commit()
    flash("Registration Successful, Please login to continue")
    return redirect(url_for('landing'))

@app.route('/sponsor_register', methods=['POST'])
def sponser_register_post():
    company_name = request.form.get('company_name')
    id = request.form.get('id')
    description = request.form.get('description')
    industry = request.form.get('industry')
    password = request.form.get('password')
    confirm = request.form.get('npassword')
    
    if not id or not password or not confirm:
        flash("Please fill all the mandatory fields")
        return redirect(url_for('sponsor_register'))

    if  not password == confirm:
        flash("Confirm and Password are not same")
        return redirect(url_for('sponsor_register'))
    
    user1 = Influencer.query.filter_by(id=id).first()
    user2 = Sponsor.query.filter_by(id=id).first()
    if user1 or user2 or id=='admin':
        flash("Please choose another username, selected username is taken")
        return redirect(url_for('sponsor_register'))

    passhash = generate_password_hash(password)

    user = Sponsor(company_name=company_name, id=id, passhash=passhash,description=description,industry=industry,flaged=False,profile='pixel-art')
    db.session.add(user)
    db.session.commit()
    flash("Registration Successful, Please login to continue")
    return redirect(url_for('landing'))

@app.route('/apply',methods=['GET','POST'])
@login_required
def apply():
    id = session.get('id')
    profile=request.form.get('profile')
    user1=Influencer.query.filter_by(id=id).first()
    user2=Sponsor.query.filter_by(id=id).first()
    user3 = Admin.query.filter_by(id=id).first()
    
    if not profile:
        return render_template('profile.html')
    elif user1:
        user1.profile=profile
        db.session.commit()
        return render_template('profile.html',user1=user1)
    elif user2:
        user2.profile=profile
        db.session.commit()
        return render_template('profile.html',user2=user2)
    elif user3:
        return render_template('profile.html',user3=user3)

@app.route('/', methods=['POST'])
def login_post():
    username = request.form.get('username')
    password = request.form.get('password')
    user1 = Influencer.query.filter_by(id=username).first()
    user2 = Sponsor.query.filter_by(id=username).first()   
    user = Admin.query.filter_by(id=username).first()
    if (not user1 or not check_password_hash(user1.passhash, password)) and (not user2 or not check_password_hash(user2.passhash, password) ) and (not user or not check_password_hash(user.passhash, password)):
        flash("Username or password is incorrect")
        return redirect(url_for('landing')) 
    elif user1 or user2:
        session['id'] = username
        return redirect(url_for('user_dashboard'))
    elif user :
        session['id'] = username
        return redirect(url_for('admin_dashboard'))
    else:
        flash("Username or password is incorrect")
        return redirect(url_for('landing'))

@app.route('/user_dashboard')
@login_required
def user_dashboard():
    id = session.get('id')
    if id is None:
        
        return redirect(url_for('landing'))  
    
    user1 = Influencer.query.filter_by(id=id).first()
    user2 = Sponsor.query.filter_by(id=id).first()
    admin = Admin.query.first()
    
    if user1:
        campaign=Campaign.query.filter_by(visibility='public')
        return render_template('user_dashboard.html', user1=user1,campaign=campaign,admin=admin )
    elif user2:
        campaign=Campaign.query.filter_by(company_name=user2.company_name).all()
        return render_template('user_dashboard.html',user2=user2,campaign=campaign,admin=admin)
    else:
        return render_template('user_dashboard.html')  
    
@app.route('/campaign_search',methods=['POST'])
@login_required
def campaign_search():
    id = session.get('id')
    if id is None:
        return redirect(url_for('landing'))  
    user2 = Sponsor.query.filter_by(id=id).first()
    campaign=Campaign.query.filter_by(company_name=user2.company_name).all()
    admin = Admin.query.first()
    search=request.form.get('search4')
    campaigns=Campaign.query.filter_by(product_name=search).first()
    if not search:
        flash('Campaign Name is empty')
        return render_template('user_dashboard.html',user2=user2,campaign=campaign,admin=admin)
    elif not campaigns:
        flash('Enter valid Campaign Name')
        return render_template('user_dashboard.html',user2=user2,campaign=campaign,admin=admin)
    else:
        return render_template('user_dashboard.html',user2=user2,campaign=campaign,admin=admin,campaign_search=campaigns)
    
@app.route('/campaign_search_influencer',methods=['POST'])
@login_required
def campaign_search_influencer():
    id = session.get('id')
    if id is None:
        return redirect(url_for('landing'))  
    user1 = Influencer.query.filter_by(id=id).first()
    campaign=Campaign.query.filter_by(visibility='public')
    admin = Admin.query.first()
    search=request.form.get('search5')
    campaigns=Campaign.query.filter_by(product_name=search).first()
    if not search:
        flash('Campaign Name is empty')
        return render_template('user_dashboard.html', user1=user1,campaign=campaign,admin=admin )
    elif not campaigns:
        flash('Enter valid Campaign Name')
        return render_template('user_dashboard.html', user1=user1,campaign=campaign,admin=admin )
    else:
        return render_template('user_dashboard.html', user1=user1,campaign=campaign,admin=admin,campaign_search=campaigns)

@app.route('/logout')
@login_required
def logout():
    session.pop('id')
    return redirect(url_for('landing'))

@app.route('/profile')
@login_required
def profile():
    id = session.get('id')
    if id is None:
        
        return redirect(url_for('landing'))  
    
    user1 = Influencer.query.filter_by(id=id).first()
    user2 = Sponsor.query.filter_by(id=id).first()
    user3 = Admin.query.filter_by(id=id).first()
    
    if user3:
        return render_template('profile.html', user3=user3)  
    elif user1:
        return render_template('profile.html', user1=user1)
    elif user2:
        return render_template('profile.html', user2=user2)
    else:
        return render_template('profile.html')  


@app.route('/delete_user')
@login_required
def delete_user():
    id=session['id']
    user1 = Influencer.query.filter_by(id=id).first()
    user2 = Sponsor.query.filter_by(id=id).first()
    if id=='admin':
        flash("You cannot delete an admin")
        return redirect(url_for('about_us'))
    if not user1 and not user2 and not id=='admin':
        flash("Invalid User ID")
        return redirect(url_for('about_us'))
    if user1:
        if user1.id != session['id'] and  session['id']=='admin':
            flash("You are not authorized to perform this action")
            return redirect(url_for('landing'))
        db.session.delete(user1)
        db.session.commit()
    if user2:
        if user2.id != session['id'] and  session['id']=='admin':
            flash("You are not authorized to perform this action")
            return redirect(url_for('landing'))
        db.session.delete(user2)
        db.session.commit()
                
    flash("Delete succcessful")
    return redirect(url_for('landing'))

@app.route('/add_campaign')
@login_required
def add_campaign():
    return render_template('add_campaign.html')

@app.route('/add_campaign', methods=['POST'])
@login_required
def add_campaign_post():
    id = session['id']
    product_name = request.form.get('product_name')
    product_category = request.form.get('product_category')  
    description = request.form.get('description')
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')
    budget = request.form.get('budget')
    goals = request.form.get('goals')
    visibility = request.form.get('visibility')
    sponsor = Sponsor.query.filter_by(id=id).first()
    camp = Campaign.query.filter_by(product_name=product_name).first()
    company_id= sponsor.id
    current_date=date.today()
    try:
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    except ValueError as e:
        flash(f"Error parsing dates: {e}")
        return redirect(url_for('ad'))
    if end_date<start_date:
        flash("Your campaign end date is before start date")
        return redirect(url_for('add_campaign'))
    elif start_date<current_date:
        flash("Your campaign cannot start before current date")
        return redirect(url_for('add_campaign'))
    elif not camp:
        user = Campaign(
            id=product_name,
            company_name=sponsor.company_name,
            product_name=product_name,
            product_category=product_category,
            description=description,
            start_date=start_date,
            end_date=end_date,
            budget=budget,
            goals=goals,
            visibility=visibility,
            company_id=company_id,
            campaign_status='initiated',
            campaign_progress=0
        )
        db.session.add(user)
        db.session.commit()
        flash("Your Campaign added successfully")
        return redirect(url_for('user_dashboard'))
    else:
        flash("Campaign for the given Product already exists")
        return redirect(url_for('add_campaign'))
    
@app.route('/ad/<id1>')
@login_required
def ad(id1):
    id = session['id']
    sponsor_ad = Ad.query.filter_by(sponsor_id=id, request_owner='Sponsor', request='requested',campaign_id=id1).all()
    influencer_ad = Ad.query.filter_by(sponsor_id=id, request_owner='Influencer', request='requested',campaign_id=id1).all()
    accepted_ad = Ad.query.filter_by(sponsor_id=id,request='accepted',campaign_id=id1).all()

    return render_template('ad.html', sponsor_ad=sponsor_ad, influencer_ad=influencer_ad, accepted_ad=accepted_ad)


@app.route('/influencer_ad')
@login_required
def influencer_ad():
    id = session['id']
    sponsor_ad = Ad.query.filter_by(influencer_id=id, request_owner='Sponsor', request='requested').all()
    influencer_ad = Ad.query.filter_by(influencer_id=id, request_owner='Influencer', request='requested').all()
    accepted_ad = Ad.query.filter_by(influencer_id=id,request='accepted').all()
    
    return render_template('influencer_ad.html', sponsor_ad=sponsor_ad, influencer_ad=influencer_ad, accepted_ad=accepted_ad)

@app.route('/ad_request/<id>')
@login_required
def ad_request(id):
    user1=Influencer.query.all()
    return render_template('ad_request.html',user1=user1,campaign_id=id)

@app.route('/influencer_search/<id>',methods=['POST'])
@login_required
def influencer_search(id):
    search=request.form.get('search2')
    influencers=Influencer.query.filter_by(name=search).first()
    user1=Influencer.query.all()
    if not search:
        flash('Influencer name is empty')
        return render_template('ad_request.html',user1=user1,campaign_id=id)
    elif not influencers:
        flash("Enter valid Influencer name")
        return render_template('ad_request.html',user1=user1,campaign_id=id)
    else:
        return render_template('ad_request.html',user1=user1,campaign_id=id,influencer_search=influencers)

@app.route('/accept_request/<int:id>')
@login_required
def accept_request(id):
    id1 = session['id']
    
    user = Ad.query.filter_by(id=id).first()
    campaign_id=user.campaign_id
    
    if not user:
        flash("Ad request not found", "error")
        return redirect(url_for('ad',id1=campaign_id))  
    
    user1 = Sponsor.query.filter_by(id=id1).first()
    user2 = Influencer.query.filter_by(id=id1).first()
    
    if user1:
        if user.ad_goal=='Waiting for Sponsor to update':
            flash("Update Ad goal first before accepting a Ad")
            return redirect(url_for('ad',id1=campaign_id))
        else:
            user.request = 'accepted'
            db.session.commit()
            contract=Contract(
            ad_id=user.id,
            campaign_id=user.campaign_id,
            influencer_id=user.influencer_id,
            sponsor_id=user.sponsor_id,
            ad_salary= user.payment_promised,
            ad_description=user.ad_goal
            )
            db.session.add(contract)
            db.session.commit()
            flash('Ad request Accepted')
            return redirect(url_for('ad',id1=campaign_id))
    if user2:
        user.request = 'accepted'
        db.session.commit()
        contract=Contract(
        ad_id=user.id,
        campaign_id=user.campaign_id,
        influencer_id=user.influencer_id,
        sponsor_id=user.sponsor_id,
        ad_salary= user.payment_promised,
        ad_description=user.ad_goal
        )
        db.session.add(contract)
        db.session.commit()
        flash('Ad request Accepted')
        return redirect(url_for('influencer_ad'))
    
    flash("Role not found", "error")
    return redirect(url_for('ad',id1=campaign_id))

@app.route('/ad_request/initiated_ad_request/<id>/<campaign_id>')
@login_required
def initiated_ad_request(id,campaign_id):
    return render_template('ad_credentials.html',campaign_id=campaign_id)

@app.route('/ad_request/initiated_ad_request/<id>/<campaign_id>', methods=['GET', 'POST'])
@login_required
def initiated_ad_request_post(id,campaign_id):
    try:
        sponsor_id = session.get('id')
        if not sponsor_id:
            flash("Session error. Please log in again.")
            return redirect(url_for('user'))

        if request.method == 'POST':
            campaign_id = campaign_id
            payment_promised = request.form.get('payment_promised')
            ad_goal=request.form.get('ad_goal')
            if not campaign_id or not payment_promised:
                flash("All fields are required.")
                return render_template('ad_credentials.html')

            request_status = "requested"
            status = "Pending"

            sponsor = Sponsor.query.filter_by(id=sponsor_id).first()
            influencer=Influencer.query.filter_by(id=id).first()
            if not sponsor:
                flash("Sponsor not found.")
                return render_template('ad_credentials.html')

            camp = Campaign.query.filter_by(id=campaign_id).first()
            if not camp:
                flash("Campaign not found.")
                return render_template('ad_credentials.html')

            if camp.company_name != sponsor.company_name:
                flash('Please provide a valid product name')
                return render_template('ad_credentials.html')

            existing_ad = Ad.query.filter_by(campaign_id=campaign_id, influencer_id=id,sponsor_id=sponsor_id).first()
            if existing_ad:
                flash("You have already requested an ad from this influencer for this campaign.")
                return redirect(url_for('ad',id1=campaign_id))

            new_ad = Ad(campaign_id=campaign_id, payment_promised=payment_promised,influencer_name=influencer.name,sponsor_name=sponsor.company_name,
                        influencer_id=id,sponsor_id=sponsor_id, request=request_status, status=status,request_owner='Sponsor',ad_progress=0,ad_goal=ad_goal)
            db.session.add(new_ad)
            db.session.commit()

            flash("Your Ad Request has been sent successfully")
            return redirect(url_for('ad',id1=campaign_id))
        else:
            return render_template('ad_credentials.html')
    except Exception as e:
        flash(f"An error occurred: {str(e)}")
        return render_template('ad_credentials.html')

@app.route('/influencer_ad_request/<id>', methods=['GET', 'POST'])
@login_required
def influencer_ad_request(id):
    id1 = session['id']
    campaign_id = id
    influencer_id = id1
    request1 = 'requested'
    payment_promised = request.form.get('payment_promised')
    status = 'Pending'
    
    campaign = Campaign.query.filter_by(id=campaign_id).first()
    if not campaign:
        flash("Campaign not found", "error")
        return redirect(url_for('user_dashboard'))
    
    sponsor_id = campaign.company_id
    sponsor=Sponsor.query.filter_by(id=sponsor_id).first()
    influencer=Influencer.query.filter_by(id=influencer_id).first()
    existing_ad = Ad.query.filter_by(campaign_id=campaign_id, influencer_id=influencer_id).first()
    
    if existing_ad:
        existing_ad.request1 = request1
        existing_ad.payment_promised = payment_promised
        existing_ad.status = status
        flash("Ad request updated successfully")
    else:
        new_ad = Ad(
            campaign_id=campaign_id,
            influencer_id=influencer_id,
            influencer_name=influencer.name,
            sponsor_name=sponsor.company_name,
            request=request1,
            payment_promised=payment_promised,
            status=status,
            sponsor_id=sponsor_id,
            request_owner='Influencer',
            ad_progress='0',
            ad_goal='Waiting for Sponsor to update'
        )
        db.session.add(new_ad)
        flash("Ad request raised successfully")
    
    db.session.commit()
    
    return redirect(url_for('user_dashboard'))

@app.route('/ad_goal/<id>',methods=['POST'])
@login_required
def ad_goal(id):
    ad_goal=request.form.get('ad_goal')
    id1=session['id']
    ad=Ad.query.filter_by(id=id).first()
    campaign_id=ad.campaign_id
    if ad.sponsor_id==id1 and ad_goal :
        ad.ad_goal=ad_goal
        db.session.commit()
        flash("Ad's Goal update successfully")
    else:
        flash("An unexpected error occured")
    return redirect(url_for('ad',id1=campaign_id))

@app.route('/change_password', methods=['POST'])
@login_required
def change_password():
    id=session['id']
    user1=Influencer.query.filter_by(id=id).first()
    user2=Sponsor.query.filter_by(id=id).first()
    user3=Admin.query.filter_by(id=id).first()
    if user1:
        platform=request.form.get("platform")
        reach=request.form.get("reach")
        category=request.form.get("category")
        current_password=request.form.get("current_password")
        new_password=request.form.get("new_password")
        mnew_password=request.form.get("mnew_password")
        if current_password:
            if check_password_hash(user1.passhash,current_password):
                if (platform or reach or category) and current_password :
                    if platform and current_password:
                        user1.platform=platform
                        db.session.commit()
                    if reach and current_password:
                        user1.reach=reach
                        db.session.commit()
                    if category and current_password:
                        user1.category=category
                        db.session.commit()
                if new_password and mnew_password and current_password :
                    if new_password == mnew_password:
                        passhash=generate_password_hash(new_password)
                        user1.passhash=passhash
                        db.session.commit()
                    else:
                        flash("Your new password and confirm password is not same")
            else:
                flash("Entered password is incorrect")
        else:
            flash("Enter your current password")    
        return redirect(url_for('profile'))
    if user2:
        description=request.form.get("description")
        industry=request.form.get("industry")
        current_password=request.form.get("current_password")
        new_password=request.form.get("new_password")
        mnew_password=request.form.get("mnew_password")
        if current_password:
            if check_password_hash(user2.passhash,current_password):
                if (description or industry) and current_password :
                    if description and current_password:
                        user2.description=description
                        db.session.commit()
                    if industry and current_password:
                        user2.industry=industry
                        db.session.commit()
                if new_password and mnew_password and current_password :
                    if new_password == mnew_password:
                        passhash=generate_password_hash(new_password)
                        user2.passhash=passhash
                        db.session.commit()
                    else:
                        flash("Your new password and confirm password is not same")
            else:
                flash("Entered password is incorrect")
        else:
            flash("Enter your current password")    
        return redirect(url_for('profile'))
    if user3:
        current_password=request.form.get("current_password")
        new_password=request.form.get("new_password")
        mnew_password=request.form.get("mnew_password")
        if current_password:
            if check_password_hash(user3.passhash,current_password):
                if new_password and mnew_password and current_password :
                    if new_password == mnew_password:
                        passhash=generate_password_hash(new_password)
                        user2.passhash=passhash
                        db.session.commit()
                    else:
                        flash("Your new password and confirm password is not same")
            else:
                flash("Entered password is incorrect")
        else:
            flash("Enter your current password")   
        return redirect(url_for('profile')) 

@app.route('/pay/<id>')
@login_required
def pay(id):
    user=Ad.query.filter_by(id=id).first()
    campaign_id=user.campaign_id
    if user.status=='Accepted':
        flash("Payment is already done")
        return redirect(url_for('ad',id1=campaign_id))
    else:
        return render_template("pay.html")


@app.route('/pay/<id>',methods=['POST'])
@login_required
def pay_post(id):
    id1=session['id']
    user=Ad.query.filter_by(id=id).first()
    campaign_id=user.campaign_id
    user.status='Accepted'
    db.session.commit()
    user1=Influencer.query.filter_by(id=id1).first()
    user2=Sponsor.query.filter_by(id=id1).first()
    if user1:
        return redirect(url_for('influencer_ad'))
    if user2:
        return redirect(url_for('ad',id1=campaign_id))

@app.route('/delete_campaign/<id>')
@login_required
def delete_campaign(id):
    id1=session['id']
    user=Campaign.query.filter_by(id=id).first()
    user2=Sponsor.query.filter_by(id=id1).first()
    if user2.id==user.company_id:
        flash('Campaign deleted successfully')
        db.session.delete(user)
        db.session.commit()
        return redirect(url_for('user_dashboard'))
    else:
        flash('You have no access to delete this campaign')
        return redirect(url_for('user_dashboard'))
    
@app.route('/rate/<int:id>', methods=['POST'])
@login_required
def rate(id):
    user = Ad.query.filter_by(id=id).first()
    if not user:
        flash('Ad not found.')
        return redirect(url_for('ad', id1=user.campaign_id))

    user1 = Influencer.query.filter_by(id=user.influencer_id).first()
    if not user1:
        flash('Influencer not found.')
        return redirect(url_for('ad', id1=user.campaign_id))

    try:
        rate = int(request.form.get('rate'))
    except ValueError:
        flash('Invalid rating value.')
        return redirect(url_for('ad', id1=user.campaign_id))

    if rate > 5:
        flash('Enter a value below 5.')
        return redirect(url_for('ad', id1=user.campaign_id))

    if user1.rating == 0:
        user1.rating = rate
        user1.no_rating = 1
    else:
        user1.rating = (user1.rating + rate) / 2
        user1.no_rating += 1

    db.session.commit()
    flash('Your rating added successfully.')
    return redirect(url_for('ad', id1=user.campaign_id))


@app.route('/update_progress/<int:id>', methods=['POST'])
@login_required
def update_progress(id):
    user = Ad.query.filter_by(id=id).first()
    if not user:
        flash('Ad not found.')
        return redirect(url_for('influencerad'))

    try:
        rate = int(request.form.get('update_progress'))
    except ValueError:
        flash('Invalid progress value.')
        return redirect(url_for('influencer_ad'))

    if rate > 100:
        flash('Percentage value cannot be above 100.')
        return redirect(url_for('influencer_ad'))

    if user.ad_progress > rate:
        flash('Progress value cannot decreases.')
        return redirect(url_for('influencer_ad'))

    else:
        user.ad_progress = rate

    db.session.commit()
    flash('Progress is updated succcessfully.')
    return redirect(url_for('influencer_ad'))


@app.route('/view_progress/<id>')
@login_required
def view_progress(id):
    campaign=Campaign.query.filter_by(id=id).first()
    id1 = campaign.company_id 
    sponsor_ad = Ad.query.filter_by(sponsor_id=id1, request_owner='Sponsor', request='requested').all()
    influencer_ad = Ad.query.filter_by(sponsor_id=id1, request_owner='Influencer', request='requested').all()
    accepted_ad = Ad.query.filter_by(sponsor_id=id1, campaign_id=id, request='accepted').all()

    total_progress = 0
    if accepted_ad:
        total_progress = round(sum(ad.ad_progress for ad in accepted_ad) /len(accepted_ad),2)

    data = [ad.ad_progress for ad in accepted_ad]
    label = [ad.influencer_id for ad in accepted_ad]

    return render_template('view_progress.html', sponsor_ad=sponsor_ad,data=data,labels=label, influencer_ad=influencer_ad, accepted_ad=accepted_ad, total_progress=total_progress)

@app.route('/view/view_progress/<id>')
@admin_required
def admin_view_progress(id):
    campaign=Campaign.query.filter_by(id=id).first()
    id1 = campaign.company_id 
    sponsor_ad = Ad.query.filter_by(sponsor_id=id1, request_owner='Sponsor', request='requested').all()
    influencer_ad = Ad.query.filter_by(sponsor_id=id1, request_owner='Influencer', request='requested').all()
    accepted_ad = Ad.query.filter_by(sponsor_id=id1, campaign_id=id, request='accepted').all()

    total_progress = 0
    if accepted_ad:
        total_progress = round(sum(ad.ad_progress for ad in accepted_ad) /len(accepted_ad),2)

    data = [ad.ad_progress for ad in accepted_ad]
    label = [ad.influencer_id for ad in accepted_ad]

    return render_template('view_progress.html', sponsor_ad=sponsor_ad,data=data,labels=label, influencer_ad=influencer_ad, accepted_ad=accepted_ad, total_progress=total_progress)


def get_user_type(user_id):
    user_types = {
        'Influencer': Influencer.query.filter_by(id=user_id).first(),
        'Admin': Admin.query.filter_by(id=user_id).first(),
        'Sponsor': Sponsor.query.filter_by(id=user_id).first()
    }
    for user_type, user in user_types.items():
        if user:
            return user_type, user
    return None, None

@app.route('/view_message/<id>')
@login_required
def view_message(id):
    id1 = session['id']
    user_type1, user1 = get_user_type(id1)
    user_type2, user2 = get_user_type(id)

    if user1 and user2:
        messages_sent = Message.query.filter_by(sender_id=user1.id, receiver_id=user2.id).order_by(Message.message_date).all()
        messages_received = Message.query.filter_by(sender_id=user2.id, receiver_id=user1.id).order_by(Message.message_date).all()
        messages = sorted(messages_sent + messages_received, key=lambda x: x.message_date)
        return render_template('view_message.html', messages=messages, sender=user1, receiver=user2, owner=user_type1)

@app.route('/send_message/<id>', methods=['POST'])
@login_required
def send_message(id):
    id1 = session['id']
    message_content = request.form.get('message_content')
    message_date = datetime.now()
    user_type1, user1 = get_user_type(id1)
    user_type2, user2 = get_user_type(id)
    user3 = Admin.query.filter_by(id=id1).first()
    if not message_content:
        flash("You can't send an empty message")
        return redirect(url_for('view_message', id=id))

    ad1=Ad.query.filter_by(influencer_id=id1).first()
    ad2=Ad.query.filter_by(sponsor_id=id1).first()

    if user1 and user2:
        if ad1 :
            new_message = Message(
                ad_id=ad1.id,
                sender_id=id1,
                receiver_id=id,
                message_date=message_date,
                message_content=message_content,
                message_owner=user_type1
            )
            db.session.add(new_message)
            db.session.commit()
        elif ad2 :
            new_message = Message(
                ad_id=ad2.id,
                sender_id=id1,
                receiver_id=id,
                message_date=message_date,
                message_content=message_content,
                message_owner=user_type1
            )
            db.session.add(new_message)
            db.session.commit()
    if user3:
        new_message = Message(
                sender_id=id1,
                receiver_id=id,
                message_date=message_date,
                message_content=message_content,
                message_owner='admin'
        )
        db.session.add(new_message)
        db.session.commit() 
    return redirect(url_for('view_message', id=id))

@app.route('/delete_ad/<int:id>', methods=['POST'])
@login_required
def delete_ad(id):
    id1 = session.get('id')
    if not id1:
        flash('Unexpected error occurred. Please login again to continue.')
        return redirect(url_for('login'))  
    
    user1 = Influencer.query.filter_by(id=id1).first()
    user2 = Sponsor.query.filter_by(id=id1).first()
    ad = Ad.query.filter_by(id=id).first()
    campaign_id=ad.campaign_id
    
    if not ad:
        flash('Ad not found.')
        return redirect(url_for('user'))  
    
    if user1:
        if ad.request == 'accepted':
            if ad.delete == 'Raised a request to delete the Ad':
                db.session.delete(ad)
                db.session.commit()
                flash("Delete request accepted")
                return redirect(url_for('influencer_ad'))
            else:
                flash("You have no authentication to raise a Ad delete request")
                return redirect(url_for('influencer_ad'))
        else:
            db.session.delete(ad)
            db.session.commit()
            flash("Delete request successful")
            return redirect(url_for('influencer_ad'))
    elif user2:
        if ad.request == 'accepted':
            ad.delete='Raised a request to delete the Ad'
            db.session.commit()
            flash('Ad delete request raised waiting approval of Influencer')
            return redirect(url_for('ad',id1=campaign_id))
        else:
            db.session.delete(ad)
            db.session.commit()
            return redirect(url_for('ad',id1=campaign_id))
    else:
        flash('Unexpected error occurred. Please try again.')
        return redirect(url_for('user'))
    
@app.route('/ad/view_contract/<int:id>')
@login_required
def view_contract(id):
    id1=session['id']
    contract=Contract.query.filter_by(ad_id=id).first()
    influencer=Influencer.query.filter_by(id=contract.influencer_id).first()
    sponsor=Sponsor.query.filter_by(id=contract.sponsor_id).first()
    user1=Influencer.query.filter_by(id=id1).first()
    user2=Sponsor.query.filter_by(id=id1).first()
    if not contract:
        flash("unexpected error occured")
        if user1:
            return render_template("influencer_ad.html")
        elif user2:
            return render_template("ad.html")
    else:
        return render_template("view_contract.html",contract=contract,sponsor=sponsor,influencer=influencer)
    
@app.route('/view_company/<id>')
@login_required
def view_company(id):
    sponsor=Sponsor.query.filter_by(id=id).first()
    if not sponsor:
        flash("unexpected error occured")
        return render_template("user_dashboard.html")
    else:
        return render_template("view_company.html",user1=sponsor)
    
@app.route('/flag/<id>')
@admin_required
def flag(id):
    user1=Influencer.query.filter_by(id=id).first()
    user2=Sponsor.query.filter_by(id=id).first()
    if user1 :
        user1.flaged=True
        db.session.commit()
        flash("User is flagged Successfully")
        return redirect(url_for('admin_dashboard'))
    elif user2:
        user2.flaged=True
        db.session.commit()
        flash("User is flagged Successfully")
        return redirect(url_for('admin_dashboard'))
    else:
        flash("Unexpected Error occured")
        return redirect(url_for('admin_dashboard'))
    
@app.route('/unflag/<id>')
@admin_required
def unflag(id):
    user1=Influencer.query.filter_by(id=id).first()
    user2=Sponsor.query.filter_by(id=id).first()
    if user1 :
        user1.flaged=False
        db.session.commit()
        flash("User is unflagged Successfully")
        return redirect(url_for('admin_dashboard'))
    elif user2:
        user2.flaged=False
        db.session.commit()
        flash("User is unflagged Successfully")
        return redirect(url_for('admin_dashboard'))
    else:
        flash("Unexpected Error occured")
        return redirect(url_for('admin_dashboard'))

@app.route("/view/<id>")
@admin_required
def view(id):
    user1=Sponsor.query.filter_by(id=id).first()
    user2=Influencer.query.filter_by(id=id).first()
    ads=Ad.query.filter_by(influencer_id=id).all()
    if user1:
        cam=Campaign.query.filter_by(company_name=user1.company_name).all()
        return render_template("view.html",user1=user1,campaign=cam)
    if user2:
        return render_template("view.html",user2=user2,ads=ads)
    
    
@app.route("/view/admin_view_ads/<id>")
@admin_required
def admin_view_ads(id):
    ads=Ad.query.filter_by(campaign_id=id).all()
    return render_template("admin_view_ads.html",ads=ads)

@app.route('/search_admin_sponsor', methods=['POST'])
@admin_required
def search_admin_sponsor():
    search=request.form.get('search')
    search1=request.form.get('search1')
    influencers=Influencer.query.filter_by(id=search1).first()
    sponsors=Sponsor.query.filter_by(id=search).first()
    campaign=Campaign.query.all()
    sponsor=Sponsor.query.all()
    influencer=Influencer.query.all()
    if not search and not search1 :
        flash("User Id field can't be left empty")
        return render_template('admin_dashboard.html',campaign=campaign,sponsor=sponsor,influencer=influencer)
    if search:
        if not sponsors:
            flash("User Id entered is incorrect")
            return render_template('admin_dashboard.html',campaign=campaign,sponsor=sponsor,influencer=influencer)
        else :
            return render_template('admin_dashboard.html',campaign=campaign,sponsor=sponsor,influencer=influencer,sponsor_search=sponsors)
    if search1:
        if not influencers:
            flash("User Id entered is incorrect")
            return render_template('admin_dashboard.html',campaign=campaign,sponsor=sponsor,influencer=influencer)
        else :
            return render_template('admin_dashboard.html',campaign=campaign,sponsor=sponsor,influencer=influencer,influencer_search=influencers)

@app.route('/edit_campaign/<id>')
@login_required
def edit_campaign(id):
    return render_template('edit_campaign.html')

@app.route('/edit_campaign/<id>',methods=['POST'])
@login_required
def edit_campaign_post(id):
    campaign=Campaign.query.filter_by(id=id).first()
    campaign_description=request.form.get("description")
    end_date=request.form.get("end_date")
    budget=request.form.get("budget")
    goals=request.form.get("goals")
    visibility=request.form.get("visibility")
    current_date=date.today()
    try:
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    except ValueError as e:
        flash(f"Error parsing dates: {e}")
        return redirect(url_for('ad'))
    if end_date<campaign.start_date:
        flash("Your campaign end date is before start date")
        return redirect(url_for('edit_campaign'))
    elif end_date<current_date:
        flash("Your campaign cannot end before current date")
        return redirect(url_for('add_campaign'))
    if campaign_description or end_date or budget or goals or visibility :
        if campaign_description:
            campaign.description=campaign_description
            db.session.commit()
        if end_date:
            campaign.end_date=end_date
            db.session.commit()
        if budget:
            campaign.budget=budget
            db.session.commit()
        if goals:
            campaign.goals=goals
            db.session.commit()
        if visibility:
            campaign.visibility=visibility
            db.session.commit()
    else:
        flash("Enter atlest one field")
    return redirect(url_for('user_dashboard'))

@app.route('/influencer_ad_edit/<id>')
@login_required
def influencer_ad_edit(id):
    return render_template('influencer_ad_edit.html')

@app.route('/influencer_ad_edit/<id>',methods=['POST'])
@login_required
def influencer_ad_edit_post(id):
    salary=request.form.get('payment_promised')
    ad=Ad.query.filter_by(id=id).first()
    if not ad :
        flash("Unexpected error occured, Try again")
        return redirect(url_for('influencer_ad_edit'))
    elif not salary:
        flash("Enter all the reqired fields")
        return redirect(url_for('influencer_ad_edit'))
    else:
        ad.payment_promised=salary
        db.session.commit()
        return redirect(url_for('influencer_ad'))
    
@app.route('/sponsor_ad_edit/<id>')
@login_required
def sponsor_ad_edit(id):
    return render_template('ad_credentials.html')

@app.route('/sponsor_ad_edit/<id>',methods=['POST'])
@login_required
def sponsor_ad_edit_post(id):
    salary=request.form.get('payment_promised')
    ad_goal=request.form.get('ad_goal')
    ad=Ad.query.filter_by(id=id).first()
    campaign_id=ad.campaign_id
    if not ad :
        flash("Unexpected error occured, Try again")
        return redirect(url_for('sponsor_ad_edit'))
    elif salary or ad_goal:
        if salary:
            ad.payment_promised=salary
            db.session.commit()
        if ad_goal:
            ad.ad_goal=ad_goal
            db.session.commit()
        return redirect(url_for('ad',id1=campaign_id))
    else:
        flash('Enter atleast on field to edit')
        return redirect(url_for('sponsor_ad_edit'))

with app.app_context():
    A=Admin.query.all()
    if not A:
        name = 'admin'
        password = 'admin'
        passhash = generate_password_hash(password)
        user = Admin(id=name,  passhash=passhash)
        db.session.add(user)
        db.session.commit()

app.run(debug=True)