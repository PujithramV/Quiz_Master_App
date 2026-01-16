from flask import Flask, redirect, render_template, request, session, url_for 
from flask_sqlalchemy import SQLAlchemy


app = Flask(__name__)

#sql_db_connect
#config ; init ; integ ; usage

app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///db.sqlite3'
db = SQLAlchemy()
db.init_app(app)



app.app_context().push()

class User(db.Model):
    __tablename__='user'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_name = db.Column(db.String, nullable=False)     #mail
    password = db.Column(db.String, nullable=False)
    full_name = db.Column(db.String, nullable=False)
    stream = db.Column(db.String, nullable=False)
    DOB = db.Column(db.String, nullable=False)
    #multi_subject = db.relationship("Subject", backref="user", lazy=True)
    
    #subject_object.u_id = Int  ;  subject_object.user = user_object (full row data)
    #user_object.multi_subject = [subject_object_1, subject_object_2] ---> subjects where the u_id = user_id (list of rows)

class Subject(db.Model):
    __tablename__='subject'
    sub_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    sub_name  = db.Column(db.String, nullable=False)
    sub_about = db.Column(db.String, nullable=False)
    chapters = db.relationship('Chapter', backref='subject', lazy=True)
    #u_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

class Chapter(db.Model):
    __tablename__='chapter'
    chap_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    chap_name = db.Column(db.String, nullable=False)
    chap_about = db.Column(db.String, nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.sub_id'), nullable=False)

class Quiz(db.Model):
    __tablename__='quiz'
    qz_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    ch_id = db.Column(db.Integer, db.ForeignKey(Chapter.chap_id), nullable=False)
    date = db.Column(db.String, nullable=False)
    time = db.Column(db.String, nullable=False)
    time_dur = db.Column(db.String, nullable=False)                 #One chapter --- Many Quizzes

class Questions(db.Model):
    __tablename__='questions'
    ques_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey(Quiz.qz_id), nullable=False)
    ques_stat = db.Column(db.String, nullable=False)
    opt_1 = db.Column(db.String, nullable=False)
    opt_2 = db.Column(db.String, nullable=False)
    opt_3 = db.Column(db.String, nullable=False)
    opt_4 = db.Column(db.String, nullable=False)                    #One Quiz can --- Many Q's

class Scores(db.Model):
    __tablename__='scores'
    sc_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey(Quiz.qz_id), nullable=False)
    uu_id = db.Column(db.Integer, db.ForeignKey(User.id), nullable=False)
    time_atmpt = db.Column(db.String, nullable=False)
    total_sc = db.Column(db.String, nullable=False)                 #One User -- Many Quizzes Score


db.create_all()     #creates the Table columns in Table
                    #use flask migration to append tables




@app.route('/', methods = ['GET', 'POST'])
def user_login():
    if request.method=='GET':
        return render_template("login.html")
    if request.method=='POST':
        u_name = request.form.get('U_Name')
        u_pass = request.form.get('U_Pass')
        print(u_name)
        print(u_pass)
        
        usercheck = User.query.filter_by(user_name = u_name).first()
        print(usercheck)

        #if True, then check the Password
        if usercheck is None:
            print("User Doesn't Exist")                 #need to show a pop-up
            return redirect('/register')
        
        else:
            if (usercheck.password==u_pass):
                return redirect('/dashboard/'+str(usercheck.id))
            else:
                return "Incorrect Password"                 #Flash pop-up



@app.route('/logout', methods=['GET', 'POST'])
def logout():
    session.clear()                 #requires SECRET_KEY of Flask ---> Do at the End
    return redirect('/')












@app.route('/register', methods = ['GET', 'POST'])
def user_reg():
    if request.method=='GET':
        return render_template("register.html")
    else:
        name = request.form.get('FName')
        passwrd = request.form.get('Pass')
        usr_name = request.form.get('Mail')
        course = request.form.get('Stream')
        dob_d = request.form.get('date_of_birth:day')
        dob_m = request.form.get('date_of_birth:month')
        dob_y = request.form.get('date_of_birth:year')
        dob = dob_d + "-" + dob_m + "-" + dob_y
        print(dob)


        #creation and instance
        new_user = User(user_name = usr_name, password = passwrd, full_name = name, stream = course, DOB = dob)     #lhs = name in db ;
                                                                                                                    #rhs = name you want to put
        db.session.add(new_user)
        db.session.commit()
        
        
        return redirect('/')






@app.route('/dashboard/<id>', methods=['GET', 'POST'])
def dashboard(id):
    if request.method=='GET':
        user = User.query.filter_by(id=int(id)).first()
        #subject_ids = Subject.query.with_entities(Subject.sub_id).all()
        #subject_names = Subject.query.with_entities(Subject.sub_name).all()
        subjects = Subject.query.all()
        
        #sub_li=[]                   #extract subject ids
        #for subids in subject_ids:
        #    print(subids)
        #    idl = list(subids)
        #    sub_li.extend(idl)
        #print(sub_li)

        #sub_ln = []                 #extract subject names
        #for subnames in subject_names:
        #    print(subnames)        
        #    subl = list(subnames)
        #    sub_ln.extend(subl)
        #print(sub_ln)

        return render_template('dashboard.html', subjects=subjects, user=user) #, sub_ids=sub_li, sub_names = sub_ln)     #lhs = dahsboard html variable ; rhs = app variable
    











@app.route('/all_users', methods=['GET'])
def all_users():
    users = User.query.all()
    print(users)                    #List of Users objects
    
    user1 = User.query.filter_by(full_name='DRV').first()                  #Give the first user whose name is VVPR  #filter_by( <name of the attribute to filer in the User Table> = <required value> )
    #user_all = User.query.filter_by(full_name = 'VVPR').all()               #Give all the users whos name is VVPR

    return render_template("all_users.html", user1=user1)









@app.route('/update/<id>', methods=['GET', 'POST'])
def update(id):
    if request.method=='GET':
        return render_template('update.html')
    
    if request.method=='POST':
        new_fname = request.form.get('FName')
        new_stream = request.form.get("Stream")
        new_uname = request.form.get('Mail')
        new_password = request.form.get('Pass')
        dob_d = request.form.get('date_of_birth:day')
        dob_m = request.form.get('date_of_birth:month')
        dob_y = request.form.get('date_of_birth:year')
        dob = dob_d + "-" + dob_m + "-" + dob_y

    user_to_update = User.query.filter_by(id=int(id)).first()

    user_to_update.full_name = new_fname
    user_to_update.stream = new_stream
    user_to_update.user_name = new_uname
    user_to_update.password = new_password
    user_to_update.DOB = dob

    db.session.commit()

    #return redirect('/dashboard/'+str(user_to_update.id))
    return redirect('/update_users')









@app.route('/delete_user/<id>', methods=['GET','POST'])
def delete_user(id):
    user_to_delete = User.query.filter_by(id=id).first()
    db.session.delete(user_to_delete)
    db.session.commit()

    return redirect('/update_users')



@app.route('/delete_subject/<id>', methods=['GET','POST'])
def delete_subject(id):
    subject = Subject.query.filter_by(sub_id=int(id)).first()
    db.session.delete(subject)
    db.session.commit()

    print("Deleted the Subject Successfully")
    return redirect('/dashboard/1')



@app.route('/delete_chapter/<id>', methods=['GET','POST'])
def delete_chapter(id):
    chapter = Chapter.query.filter_by(chap_id=int(id)).first()
    subj_id = chapter.subject_id                    #to return to the subject dashboard we're in

    db.session.delete(chapter)
    db.session.commit()
    

    print("Deleted the Subject Successfully")
    return redirect('/dashboard_sub/'+str(subj_id))













@app.route('/update_users', methods=['GET', 'POST'])
def update_users():
    if request.method=='GET':
        users = User.query.all()
        return render_template('update_users.html', users=users)




@app.route('/user_create', methods=['GET', 'POST'])
def user_create():
    if request.method=='GET':
        return render_template("user_create.html")
    else:
        name = request.form.get('FName')
        passwrd = request.form.get('Pass')
        usr_name = request.form.get('Mail')
        course = request.form.get('Stream')
        dob_d = request.form.get('date_of_birth:day')
        dob_m = request.form.get('date_of_birth:month')
        dob_y = request.form.get('date_of_birth:year')
        dob = dob_d + "-" + dob_m + "-" + dob_y
        print(dob)


        #creation and instance
        new_user = User(user_name = usr_name, password = passwrd, full_name = name, stream = course, DOB = dob)     #lhs = name in db ;
                                                                                                                    #rhs = name you want to put
        db.session.add(new_user)
        db.session.commit()
        
        
        return redirect('/update_users')












@app.route('/new_sub', methods = ['GET', 'POST'])
def new_sub():
    if request.method=='GET':
        return render_template("new_sub.html")
    else:
        sub_name = request.form.get('Subject')
        sub_about = request.form.get('About')


        #creation and instance
        new_subject = Subject(sub_name = sub_name, sub_about = sub_about)

        db.session.add(new_subject)
        db.session.commit()
        
        return redirect('/dashboard/1')





@app.route('/sub_edit/<id>', methods=['GET', 'POST'])
def sub_edit(id):
    if request.method=='GET':
        return render_template('edit_sub.html')
    
    if request.method=='POST':
        sub_name = request.form.get('Subject')
        sub_about = request.form.get('About')

    subject_to_update = Subject.query.filter_by(sub_id=id).first()

    subject_to_update.sub_name = sub_name
    subject_to_update.sub_about = sub_about

    db.session.commit()

    return redirect('/dashboard/1')




@app.route('/dashboard_sub/<id>', methods=['GET', 'POST'])
def dashboard_sub(id):
    if request.method=='GET':
        subjects = Subject.query.filter_by(sub_id=int(id)).first()
        subj_id = subjects.sub_id

        chapters = Chapter.query.filter_by(subject_id=int(subj_id)).all()
        #chapters = Chapter.query.all()

        return render_template('dashboard_sub.html', subjects=subjects, chapters=chapters)













@app.route('/new_chap/<id>', methods=['GET','POST'])
def new_chap(id):
    if request.method=='GET':
        return render_template("new_chap.html")
    if request.method=='POST':
        chap_name = request.form.get('Chapter')
        chap_about = request.form.get('About')
        subject_id = int(id)


        #creation and instance
        new_chapter = Chapter(chap_name = chap_name, chap_about = chap_about, subject_id = subject_id)

        db.session.add(new_chapter)
        db.session.commit()

        return redirect('/dashboard_sub/'+str(subject_id))
    



@app.route('/chap_edit/<id>', methods=['GET', 'POST'])
def chap_edit(id):
    if request.method=='GET':
        return render_template('edit_chap.html')
    
    if request.method=='POST':
        chap_name = request.form.get('Chapter')
        chap_about = request.form.get('About')

    chapter_to_update = Chapter.query.filter_by(chap_id=int(id)).first()

    chapter_to_update.chap_name = chap_name
    chapter_to_update.chap_about = chap_about

    db.session.commit()

    return redirect('/dashboard_sub/'+str(chapter_to_update.subject_id))




#Need to OPEN Chapter and then create Quizzes ---> having Q's and Options




app.run(debug=True)