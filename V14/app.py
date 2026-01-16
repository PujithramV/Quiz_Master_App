from flask import Flask, g, redirect, render_template, request, session, url_for 
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import and_, or_


app = Flask(__name__)
app.secret_key = '1a2b3c4d5e'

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

class User_Subject(db.Model):
    __tablename__='user_subject'
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.sub_id'), primary_key=True)           #Composite primary key

class Chapter(db.Model):
    __tablename__='chapter'
    chap_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.sub_id'), nullable=False)
    chap_name = db.Column(db.String, nullable=False)
    chap_about = db.Column(db.String, nullable=False)
    quizzes = db.relationship('Quiz', backref='chapter', lazy=True)

class Quiz(db.Model):
    __tablename__='quiz'
    qz_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    ch_id = db.Column(db.Integer, db.ForeignKey('chapter.chap_id'), nullable=False)
    qz_name = db.Column(db.String, nullable=False)
    #no_ques = db.Column(db.Integer, nullable=False)
    date = db.Column(db.String, nullable=False)
    time = db.Column(db.String, nullable=False)
    time_dur = db.Column(db.String, nullable=False)                 #One chapter --- Many Quizzes
    questions = db.relationship('Questions', backref='quiz', lazy=True)

class Questions(db.Model):
    __tablename__='questions'
    ques_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.qz_id'), nullable=False)
    ques_stat = db.Column(db.String, nullable=False)
    opt_1 = db.Column(db.String, nullable=False)
    opt_2 = db.Column(db.String, nullable=False)
    opt_3 = db.Column(db.String, nullable=False)
    opt_4 = db.Column(db.String, nullable=False)                    #One Quiz can --- Many Q's
    opt_c = db.Column(db.String, nullable=False)

class Scores(db.Model):
    __tablename__='scores'
    sc_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey(Quiz.qz_id), nullable=False)
    uu_id = db.Column(db.Integer, db.ForeignKey(User.id), nullable=False)
    time_atmpt = db.Column(db.String, nullable=False)
    total_sc = db.Column(db.Integer, nullable=False)                 #One User -- Many Quizzes Score


db.create_all()     #creates the Table columns in Table
                    #use flask migration to append tables






@app.route('/', methods = ['GET', 'POST'])
def user_login():
    if request.method=='GET':
        exist_admin = User.query.get(1)
        print(exist_admin)

        if((exist_admin == "admin@gmail.com") or (exist_admin == 123456)):
            return render_template("login.html")
        
        if(exist_admin == None):
            admin_user = User(id = 1, user_name = 'admin@gmail.com', password = 123456, full_name='Admin', stream='PCM-B-CS-IP', DOB='1-1-1')
            db.session.add(admin_user)
            db.session.commit()

            return render_template("login.html")
        
        else:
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
                if(u_name == 'admin@gmail.com'):
                    return redirect('/dashboard/'+str(usercheck.id))
                else:
                    return redirect('/user_dashboard/'+str(usercheck.id))
            else:
                return "Incorrect Password"                 #Flash pop-up



@app.route('/logout', methods=['GET', 'POST'])
def logout():
    #session.clear()                 #requires SECRET_KEY of Flask ---> Do at the End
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

        if(course=='' or dob=='--' or passwrd==''):
            return "Enter All Details to Register Successfully"
        else:
            new_user = User(user_name = usr_name, password = passwrd, full_name = name, stream = course, DOB = dob)     #lhs = name in db ;
                                                                                                                    #rhs = name you want to put
            db.session.add(new_user)
            db.session.commit()
            return redirect('/')


















@app.route('/dashboard/<id>', methods=['GET', 'POST'])
def dashboard(id):
    if request.method=='GET':
        user = User.query.filter_by(id=int(id)).first()
        if(user.id == 1):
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
        else:
            return "User NOT Allowed. Admins ONLY"
    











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
        user_det = User.query.get(int(id))
        return render_template('update.html', user_det=user_det)
    
    if request.method=='POST':
        new_fname = request.form.get('FName')
        new_stream = request.form.get("Stream")
        new_uname = request.form.get('Mail')
        new_password = request.form.get('Pass')
        dob_d = request.form.get('date_of_birth:day')
        dob_m = request.form.get('date_of_birth:month')
        dob_y = request.form.get('date_of_birth:year')
        dob = dob_d + "-" + dob_m + "-" + dob_y

        if(new_stream=='' or dob=='--' or new_password==''):
            return "Enter ALL Details to Register"
        else:
            user_to_update = User.query.filter_by(id=int(id)).first()

            user_to_update.full_name = new_fname
            user_to_update.stream = new_stream
            user_to_update.user_name = new_uname
            user_to_update.password = new_password
            user_to_update.DOB = dob

            db.session.commit()

            #return redirect('/dashboard/'+str(user_to_update.id))
            return redirect('/update_users/1')
















@app.route('/delete_user/<id>', methods=['GET','POST'])
def delete_user(id):
    user_to_delete = User.query.filter_by(id=int(id)).first()
    db.session.delete(user_to_delete)
    db.session.commit()
    
    print("Deleted the User Successfully")
    return redirect('/update_users/1')



@app.route('/delete_subject/<id>', methods=['GET','POST'])
def delete_subject(id):
    subject = Subject.query.filter_by(sub_id=int(id)).first()
    
    chapter = Chapter.query.filter_by(subject_id = int(id)).first()

    if chapter:
        c_id = chapter.chap_id
        quiz = Quiz.query.filter_by(ch_id = c_id).first()
        if quiz:
            qz_id = quiz.qz_id
            Questions.query.filter_by(quiz_id=qz_id).delete()
            Quiz.query.filter_by(ch_id=c_id).delete()
            Chapter.query.filter_by(subject_id=int(id)).delete()
            Subject.query.filter_by(sub_id=int(id)).delete()
            db.session.commit()
        else:
            Chapter.query.filter_by(subject_id=int(id)).delete()
            Subject.query.filter_by(sub_id=int(id)).delete()
            db.session.commit()
    else:
        db.session.delete(subject)
        db.session.commit()

    print("Deleted the Subject Successfully")
    return redirect('/dashboard/1')



@app.route('/delete_chapter/<id>', methods=['GET','POST'])
def delete_chapter(id):
    chapter = Chapter.query.filter_by(chap_id=int(id)).first()
    subj_id = chapter.subject_id                    #to return to the subject dashboard we're in

    quiz = Quiz.query.filter_by(ch_id = int(id)).first()
    if quiz:
        qz_id = quiz.qz_id
        Questions.query.filter_by(quiz_id=qz_id).delete()
        Quiz.query.filter_by(ch_id=int(id)).delete()
        Chapter.query.filter_by(chap_id=int(id)).delete()
        db.session.commit()
    else:
        db.session.delete(chapter)
        db.session.commit()

    print("Deleted the Chapter Successfully")
    return redirect('/dashboard_sub/'+str(subj_id))



@app.route('/delete_quiz/<id>', methods=['GET','POST'])
def delete_quiz(id):   
    quiz = Quiz.query.filter_by(qz_id=int(id)).first()
    chapt_id = quiz.ch_id                                       #to return to the subject dashboard we're in

    Questions.query.filter_by(quiz_id=int(id)).delete()         #delete the questions in Quiz 1st ; then the Quiz
    Quiz.query.filter_by(qz_id=int(id)).delete()                #else, becomes "Integrity Error as NOT NULL" & Cascading Issue
    db.session.commit()
    

    print("Deleted the Quiz Successfully")
    return redirect('/dashboard_chap/'+str(chapt_id))



@app.route('/delete_question/<id>', methods=['GET','POST'])
def delete_question(id):
    question = Questions.query.filter_by(ques_id=int(id)).first()
    quiz_id = question.quiz_id                    #to return to the subject dashboard we're in

    db.session.delete(question)
    db.session.commit()
    

    print("Deleted the Quiz Successfully")
    return redirect('/dashboard_quiz/'+str(quiz_id))




















@app.route('/update_users/<id>', methods=['GET', 'POST'])
def update_users(id):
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

        if(course=='' or dob=='--' or passwrd==''):
            return "Enter all Details to Add Successfully"
        else:
            new_user = User(user_name = usr_name, password = passwrd, full_name = name, stream = course, DOB = dob)     #lhs = name in db ;
                                                                                                                    #rhs = name you want to put
            db.session.add(new_user)
            db.session.commit()
            return redirect('/update_users/1')
















@app.route('/dashboard_sub/<id>', methods=['GET', 'POST'])
def dashboard_sub(id):
    if request.method=='GET':
        subjects = Subject.query.filter_by(sub_id=int(id)).first()
        global subj_id
        subj_id = subjects.sub_id

        chapters = Chapter.query.filter_by(subject_id=int(subj_id)).all()
        #chapters = Chapter.query.all()

        return render_template('dashboard_sub.html', subjects=subjects, chapters=chapters)




@app.route('/dashboard_chap/<id>', methods=['GET', 'POST'])
def dashboard_chap(id):
    if request.method=='GET':
        chapters = Chapter.query.filter_by(chap_id=int(id)).first()
        global chapt_id
        chapt_id = chapters.chap_id
        
        sub_id = chapters.subject_id

        quizzes = Quiz.query.filter_by(ch_id=int(chapt_id)).all()

        return render_template('dashboard_chap.html', quizzes=quizzes, chapters=chapters, sub_id=sub_id)




@app.route('/dashboard_quiz/<id>', methods=['GET', 'POST'])
def dashboard_quiz(id):
    if request.method=='GET':
        quizzes = Quiz.query.filter_by(qz_id=int(id)).first()
        global qiz_id
        qiz_id = quizzes.qz_id
        
        chap_id = quizzes.ch_id

        questions = Questions.query.filter_by(quiz_id=int(qiz_id)).all()

        return render_template('dashboard_quiz.html', quizzes=quizzes, questions=questions, chap_id=chap_id)



@app.route('/dashboard_question/<id>', methods=['GET', 'POST'])
def dashboard_question(id):
    if request.method=='GET':
        questions = Questions.query.filter_by(ques_id=int(id)).first()
        global qes_id
        qes_id = questions.ques_id
        
        qz_id = questions.quiz_id

        ques_dets = Questions.query.filter_by(ques_id=int(qes_id)).all()

        return render_template('dashboard_ques.html', questions=questions, ques_dets=ques_dets, qz_id=qz_id)











@app.route('/new_sub', methods = ['GET', 'POST'])
def new_sub():
    if request.method=='GET':
        return render_template("new_sub.html")
    else:
        sub_name = request.form.get('Subject')
        sub_about = request.form.get('About')

        exist_subject = Subject.query.filter_by(sub_name = sub_name).first()

        if(exist_subject != None):
            if(sub_name == exist_subject.sub_name):
                if(sub_name=='' or sub_about==''):
                    return "Enter ALL the Details to Update"
                return "Subject Name Already EXISTS..."
        else:
            if(exist_subject == None):
                if(sub_name=='' or sub_about==''):
                    return "Enter ALL the Details to Update"
                else:
                    #creation and instance
                    new_subject = Subject(sub_name = sub_name, sub_about = sub_about)

                    db.session.add(new_subject)
                    db.session.commit()
                
                    return redirect('/dashboard/1')




@app.route('/sub_edit/<id>', methods=['GET', 'POST'])
def sub_edit(id):
    if request.method=='GET':
        subject = Subject.query.get(int(id))
        return render_template('edit_sub.html', subject=subject)
    
    if request.method=='POST':
        sub_name = request.form.get('Subject')
        sub_about = request.form.get('About')

        exist_subject = Subject.query.filter_by(sub_name = sub_name).first()
        
        if(sub_name=='' or sub_about==''):
            return "Enter ALL the Details to Update"
        else:
            subject_to_update = Subject.query.filter_by(sub_id=int(id)).first()

            subject_to_update.sub_name = sub_name
            subject_to_update.sub_about = sub_about

            db.session.commit()
            return redirect('/dashboard/1')
















@app.route('/new_chap/<id>', methods=['GET','POST'])
def new_chap(id):
    if request.method=='GET':
        return render_template("new_chap.html")
    if request.method=='POST':
        chap_name = request.form.get('Chapter')
        chap_about = request.form.get('About')
        subject_id = int(id)

        exist_chapter = Chapter.query.filter_by(chap_name = chap_name).first()

        if(exist_chapter != None):
            if(chap_name == exist_chapter.chap_name):
                if(chap_name=='' or chap_about==''):
                    return "Enter ALL the Details to Update"
                return "Chapter Name Already EXISTS..."
        else:
            if(exist_chapter == None):
                if(chap_name=='' or chap_about==''):
                    return "Enter ALL the Details to Update"
                else:
                    #creation and instance
                    new_chapter = Chapter(chap_name = chap_name, chap_about = chap_about, subject_id = subject_id)

                    db.session.add(new_chapter)
                    db.session.commit()

                    return redirect('/dashboard_sub/'+str(subject_id))
    




@app.route('/chap_edit/<id>', methods=['GET', 'POST'])
def chap_edit(id):
    if request.method=='GET':
        chap_dets = Chapter.query.filter_by(chap_id=int(id)).first()
        sub_id = chap_dets.subject_id
        chapter = Chapter.query.get(int(id))
        return render_template('edit_chap.html', sub_id = sub_id, chapter=chapter)
    
    if request.method=='POST':
        chap_name = request.form.get('Chapter')
        chap_about = request.form.get('About')

        #exist_chapter = Chapter.query.filter_by(chap_name = chap_name).first()

        
        if(chap_name=='' or chap_about==''):
            return "Enter ALL the Details to Update"
                
        else:
            chapter_to_update = Chapter.query.filter_by(chap_id=int(id)).first()

            chapter_to_update.chap_name = chap_name
            chapter_to_update.chap_about = chap_about

            db.session.commit()

            return redirect('/dashboard_sub/'+str(chapter_to_update.subject_id))













@app.route('/new_quiz/<id>', methods=['GET', 'POST'])
def new_quiz(id):
    if request.method=='GET':
        return render_template("new_quiz.html")
    if request.method=='POST':
        qz_name = request.form.get('Name')
        d = request.form.get('day')
        m = request.form.get('month')
        y = request.form.get('year')
        date = d + "-" + m + "-" + y
        print(date)

        thr = request.form.get('hour')
        tmin = request.form.get('minute')
        tampm = request.form.get('ampm')
        time = thr + ":" + tmin + " " + tampm
        print(time)

        dhr = request.form.get('dhour')
        dmin = request.form.get('dminute')
        duration = dhr + ":" + dmin
        print(duration)


        chapter_id = int(id)

        exist_quiz = Quiz.query.filter_by(qz_name = qz_name).first()

        if(exist_quiz != None):
            if(qz_name == exist_quiz.qz_name):
                if(qz_name=='' or date=='--' or time==': ' or duration==':'):
                    return "Enter ALL the Details to Update"
                return "Quiz Name Already EXISTS..."
        else:
            if(exist_quiz == None):
                if(qz_name=='' or date=='--' or time==': ' or duration==':'):
                    return "Enter ALL the Details to Update"
                else:
                    #creation and instance
                    new_quiz = Quiz(qz_name = qz_name, date = date, time = time, time_dur = duration, ch_id = chapter_id)

                    db.session.add(new_quiz)
                    db.session.commit()

                    return redirect('/dashboard_chap/'+str(chapter_id))



@app.route('/quiz_edit/<id>', methods=['GET', 'POST'])
def quiz_edit(id):
    if request.method=='GET':
        qz_dets = Quiz.query.filter_by(qz_id = int(id)).first()
        chap_id = qz_dets.ch_id
        quiz = Quiz.query.get(int(id))
        return render_template('edit_quiz.html', chap_id=chap_id, quiz=quiz)
    
    if request.method=='POST':
        new_qz_name = request.form.get('Name')
        
        new_day = request.form.get("day")
        new_month = request.form.get('month')
        new_year = request.form.get('year')
        new_date = new_day + "-" + new_month + "-" + new_year
        
        new_hour = request.form.get('hour')
        new_minute = request.form.get('minute')
        new_ampm = request.form.get('ampm')
        new_time = new_hour + ":" + new_minute + " " + new_ampm

        new_dhour = request.form.get('dhour')
        new_dminute = request.form.get('dminute')
        new_duration = new_dhour + ":" + new_dminute

        #exist_quiz = Quiz.query.filter_by(qz_name = new_qz_name).first()


        if(new_qz_name=='' or new_date=='--' or new_time==': ' or new_duration==':'):
            return "Enter ALL the Details to Update"
        else:
            quiz_to_update = Quiz.query.filter_by(qz_id=int(id)).first()
            chapt_id = quiz_to_update.ch_id

            quiz_to_update.qz_name = new_qz_name
            quiz_to_update.date = new_date
            quiz_to_update.time = new_time
            quiz_to_update.time_dur = new_duration

            db.session.commit()


            return redirect('/dashboard_chap/'+str(chapt_id))










@app.route('/new_question/<id>', methods=['GET', 'POST'])
def new_question(id):
    options = None
    if request.method=='GET':
        return render_template("new_question.html", options=options)
    if request.method=='POST':
        qs_stat = request.form.get('Name')

        option1 = request.form.get('opt1')
        option2 = request.form.get('opt2')
        option3 = request.form.get('opt3')
        option4 = request.form.get('opt4')
        option_c = request.form.get('opt_c')
      
        quiz_id = int(id)

        exist_question = Questions.query.filter_by(ques_stat = qs_stat).first()
        #print(exist_question.ques_stat)
        #print(qs_stat)

        if(exist_question != None):
            if qs_stat == exist_question.ques_stat:
                if (qs_stat=='' or option1=='' or option2=='' or option3=='' or option4=='' or option_c==''):
                    return "Enter ALL the Details to Update"
                return "Question Statement Already EXISTS..."
        else:
            if(exist_question == None):
                if (qs_stat=='' or option1=='' or option2=='' or option3=='' or option4=='' or option_c==''):
                    return "Enter ALL the Details to Update"
                else:
                    #creation and instance
                    new_question = Questions(ques_stat = qs_stat, opt_1 = option1, opt_2 = option2, opt_3 = option3, opt_4 = option4, opt_c = option_c, quiz_id = quiz_id)

                    db.session.add(new_question)
                    db.session.commit()

                    return redirect('/dashboard_quiz/'+str(quiz_id))




@app.route('/question_edit/<id>', methods=['GET', 'POST'])
def question_edit(id):
    if request.method=='GET':
        ques_dets = Questions.query.filter_by(ques_id = int(id)).first()
        quiz_id = ques_dets.quiz_id
        question = Questions.query.get(int(id))
        return render_template('edit_question.html', quiz_id = quiz_id, ques_dets = ques_dets, question = question)
    
    #Need to show ALL Content in Webpage --- retireve all data that's put already and render
    
    if request.method=='POST':
        
        new_ques_stat = request.form.get('Name')
        
        new_option1 = request.form.get('opt1')
        new_option2 = request.form.get('opt2')
        new_option3 = request.form.get('opt3')
        new_option4 = request.form.get('opt4')
        new_option_c = request.form.get('opt_c')

        #exist_question = Questions.query.filter_by(ques_stat = new_ques_stat).first()

        
        if(new_ques_stat=='' or new_option1=='' or new_option2=='' or new_option3=='' or new_option4=='' or new_option_c==''):
            return "Enter ALL the Details to Update"
        
        else:
            ques_to_update = Questions.query.filter_by(ques_id=int(id)).first()
            qz_id = ques_to_update.quiz_id

            ques_to_update.ques_stat = new_ques_stat
            ques_to_update.opt_1 = new_option1
            ques_to_update.opt_2 = new_option2
            ques_to_update.opt_3 = new_option3
            ques_to_update.opt_4 = new_option4
            ques_to_update.opt_c = new_option_c

            db.session.commit()

            return redirect('/dashboard_quiz/'+str(qz_id))














@app.route('/quizzes/<id>', methods=['GET', 'POST'])
def quizzes(id):
    if request.method=='GET':
        #quizzes = Quiz.query.all()
        #chapters = Chapter.query.all()
        #subjects = Subject.query.all()

        quizzes = db.session.query(
            Quiz.qz_id.label('qz_id'),
            Quiz.qz_name.label('qz_name'),
            Quiz.date.label('date'),                        #Using DBMS Concept of JOINS
            Quiz.time.label('time'),
            Quiz.time_dur.label('time_dur'),
            Chapter.chap_name.label('chap_name'),
            Subject.sub_name.label('sub_name')
            ).join(Chapter, Quiz.ch_id == Chapter.chap_id) \
                .join(Subject, Chapter.subject_id == Subject.sub_id) \
                    .all()

        #chapter name
        #qz_ch_id = quizzes.ch_id
        #chapter = Chapter.query.filter_by(chap_id=qz_ch_id).first()

        #subject name
        #ch_sub_id = chapter.subject_id
        #subject = Subject.query.filter_by(sub_id=ch_sub_id).first()

        return render_template('update_quizzes.html', quizzes=quizzes)

        












#-------------------------------------------- USER SIDE ------------------------------------------------------#












@app.route('/user_dashboard/<id>', methods=['GET', 'POST'])
def user_dashboard(id):
    if request.method=='GET':
        user = User.query.filter_by(id=int(id)).first()
        user_stream = user.stream
        stream_subs = user_stream.split("-")                    #['PCM','CS']

        subject_map = {"PCM" : "Physics, Phy, Chemistry, Chem, Mathematics, Maths",
                       "PCB" : "Physics, Phy, Chemistry, Chem, Biology, Bio",
                       "CS" : "Computer Science, CS",
                       "IP" : "Informatics Practices, IP"}

        stream_to_sub_name = []
        for i in stream_subs:
            if i in subject_map:
                stream_to_sub_name.append(subject_map[i])
        #print(stream_to_sub_name)
        
        sub_name_sep = []
        for sub in stream_to_sub_name:
            sub_name_sep.extend(sub.split(", "))
        #print(sub_name_sep)



        user_sub_map = Subject.query.filter(Subject.sub_name.in_(sub_name_sep)).all()

        #user_sub_map = Subject.query.filter(Subject.sub_name.in_(stream_to_sub_name)).all()

        for sub in user_sub_map:
            existing_mapping = User_Subject.query.filter_by(user_id=user.id, subject_id=sub.sub_id).first()
            if not existing_mapping:
                mapping = User_Subject(user_id = user.id, subject_id = sub.sub_id)
                db.session.add(mapping)
                db.session.commit()



        quizzes = db.session.query(
        Quiz.qz_id.label('qz_id'),
        Quiz.qz_name.label('qz_name'),
        Quiz.date.label('date'),                        #Using DBMS Concept of JOINS 
        Quiz.time.label('time'),
        Quiz.time_dur.label('time_dur'),
        Chapter.chap_name.label('chap_name'),
        Subject.sub_name.label('sub_name'),
        db.func.count(Questions.ques_id).label('question_count')
        ).join(Chapter, Quiz.ch_id == Chapter.chap_id) \
            .join(Subject, Chapter.subject_id == Subject.sub_id) \
                .outerjoin(Questions, Quiz.qz_id == Questions.quiz_id) \
                    .join(User_Subject, Subject.sub_id == User_Subject.subject_id) \
                        .filter(User_Subject.user_id == id) \
                            .group_by(Quiz.qz_id, Chapter.chap_name, Subject.sub_name) \
                                .all()
        
        print(quizzes)

        submitted_quizzes = []
        scores = Scores.query.filter_by(uu_id=int(id)).all()
        for score in scores:
            submitted_quizzes.append(score.quiz_id)

        remain_quizzes = []
        for quiz in quizzes:
            if quiz.qz_id not in submitted_quizzes:
                remain_quizzes.append(quiz)

        
        return render_template('user_dashboard.html', user=user, quizzes=remain_quizzes)








@app.route('/user_profile/<id>', methods=['GET', 'POST'])
def user_profile(id):
    if request.method=='GET':
        user = User.query.filter_by(id = int(id)).first()
        
        return render_template('user_profile.html', user=user)
    







@app.route('/quiz_start/<id>/<u_id>/<q_index>', methods=['GET', 'POST'])
def quiz_start(id, u_id, q_index):
    if request.method=='GET':

        user_id = int(u_id)
        quiz = Quiz.query.filter_by(qz_id = int(id)).first()

        #ch_id = quiz.ch_id
        #chapter = Chapter.query.filter_by(chap_id = ch_id).first()
        #sub_id = chapter.subject_id

        qz_id = quiz.qz_id
        ch_id = quiz.ch_id
        qz_name = quiz.qz_name
        qz_date = quiz.date
        qz_time = quiz.time
        qz_duration = quiz.time_dur

        questions = Questions.query.filter_by(quiz_id = int(id)).all()
        total_qs = len(questions)
        print(total_qs)

        index = int(q_index)
        if (index > total_qs):
            return redirect(url_for('result', id = id, u_id = u_id))
            #render another template where it doens't contain save and next button & get only last id Q
        

        curr_ques = questions[index-1]
        print(curr_ques)

        opt1 = curr_ques.opt_1
        opt2 = curr_ques.opt_2
        opt3 = curr_ques.opt_3
        opt4 = curr_ques.opt_4
        
        print(opt1)


        exist_score = Scores.query.filter_by(uu_id = user_id, quiz_id = int(id)).first()
        
        if not exist_score:
            new_score = Scores(uu_id = user_id, quiz_id = int(id), time_atmpt = qz_time, total_sc = 0)
            db.session.add(new_score)
            db.session.commit()
        else:
            sc_upd = Scores.query.filter_by(uu_id = user_id, quiz_id = int(id)).first()
            sc_up = sc_upd.total_sc
            print(sc_up)

        return render_template('start_quiz.html', curr_ques=curr_ques, index=index, total_qs = total_qs, qz_name=qz_name, opt1=opt1, opt2=opt2, opt3=opt3, opt4=opt4, qz_id=qz_id, user_id=user_id)
    

    if request.method=='POST':
    
        user_ans = request.form.get('answer')
        print(user_ans)
        questions = Questions.query.filter_by(quiz_id = int(id)).all()

        index = int(q_index)
        user_id = int(u_id)


        curr_ques = questions[index-1]
        crt_opt = curr_ques.opt_c
        print(crt_opt)

        if(user_ans == crt_opt):
            score_in = 1
        else:
            score_in = 0

        exist_score = Scores.query.filter_by(uu_id = user_id, quiz_id = int(id)).first()

        exist_score.total_sc += score_in
        db.session.commit()
        print(exist_score.total_sc)

        #if exist_score:
        #    exist_score.total_sc += score_in
        #    sc = exist_score.total_sc                                  #Problem with this, rest all working, due to this --- not storing scores
        #else:
        #    sc = score_in
        #    new_score = Scores(uu_id = user_id, quiz_id = int(id), time_atmpt = qz_time, total_sc = sc)
        #    db.session.add(new_score)

        #final_sc = Scores(uu_id = user_id, quiz_id = int(id), time_atmpt = '1111', total_sc = sc)
        #db.session.add(final_sc)   
        #db.session.commit()

        return redirect(url_for('quiz_start', id = id, u_id = u_id, q_index = index + 1))













@app.route('/result/<id>/<u_id>', methods=['GET', 'POST'])
def result(id, u_id):
    if request.method=='GET':

        qz_id = int(id)
        user_id = int(u_id)

        scores = Scores.query.filter_by(uu_id = user_id, quiz_id = qz_id).first()
        questions = Questions.query.filter_by(quiz_id = qz_id).all()
        total_qs = len(questions)
        score = scores.total_sc

        all_quizzes = Quiz.query.all()
        submitted_quizzes = []
        scores = Scores.query.filter_by(uu_id=user_id).all()
        for score in scores:
            submitted_quizzes.append(score.quiz_id)

        remain_quizzes = []
        for quiz in all_quizzes:
            if quiz.qz_id not in submitted_quizzes:
                remain_quizzes.append(quiz)


        

        return render_template('result_quiz.html', id=id, u_id=u_id, total_qs=total_qs, score=score)








#DO THIS LATER.....
@app.route('/user_scores/<id>', methods=['GET', 'POST'])
def scores(id):
    if request.method=='GET':
        u_id = int(id)

        user = User.query.filter_by(id = u_id).first()

        quizzes = db.session.query(
        Quiz.qz_id.label('qz_id'),
        Quiz.qz_name.label('qz_name'),
        Quiz.date.label('date'),                        #Using DBMS Concept of JOINS 
        Quiz.time.label('time'),
        Quiz.time_dur.label('time_dur'),
        Chapter.chap_name.label('chap_name'),
        Subject.sub_name.label('sub_name'),
        db.func.count(Questions.ques_id).label('question_count'),
        Scores.total_sc.label('total_sc')
        ).join(Chapter, Quiz.ch_id == Chapter.chap_id) \
            .join(Subject, Chapter.subject_id == Subject.sub_id) \
                .outerjoin(Questions, Quiz.qz_id == Questions.quiz_id) \
                    .join(User_Subject, Subject.sub_id == User_Subject.subject_id) \
                        .outerjoin(Scores, db.and_(Scores.quiz_id == Quiz.qz_id, Scores.uu_id == User_Subject.user_id)) \
                            .filter(User_Subject.user_id == id) \
                                .group_by(Quiz.qz_id, Chapter.chap_name, Subject.sub_name, Scores.total_sc) \
                                    .all()
        
        return render_template('user_scores.html', user = user, quizzes = quizzes)











@app.route('/search/<id>', methods=['GET', 'POST'])
def search(id):
    if request.method=='GET':

        user = User.query.filter_by(id = int(id)).first()

        query = request.args.get('search', '').strip()

        results = db.session.query(
        Quiz.qz_id.label('qz_id'),
        Quiz.qz_name.label('qz_name'),
        Quiz.date.label('date'),
        Quiz.time.label('time'),
        Quiz.time_dur.label('time_dur'),
        Chapter.chap_name.label('chap_name'),
        Subject.sub_name.label('sub_name'),
        db.func.count(Questions.ques_id).label('question_count')
        ).join(Chapter, Quiz.ch_id == Chapter.chap_id) \
            .join(Subject, Chapter.subject_id == Subject.sub_id) \
                .outerjoin(Questions, Quiz.qz_id == Questions.quiz_id) \
                    .filter(
                        Quiz.qz_name.ilike(f"%{query}%") |  # Search in quiz name
                        Chapter.chap_name.ilike(f"%{query}%") |  # Search in chapter name
                        Subject.sub_name.ilike(f"%{query}%")  # Search in subject name
                        ) \
                            .group_by(Quiz.qz_id, Chapter.chap_name, Subject.sub_name) \
                                .all()
        
        return render_template('user_search.html', quizzes=results, query=query, user=user)     





@app.route('/search_admin/<id>', methods=['GET', 'POST'])
def admin_search(id):
    if request.method=='GET':

        us = User.query.filter_by(id = int(id)).first()
        query = request.args.get('search', '').strip()
        print(query)

        user_results = User.query.filter(
            or_(
                User.full_name.ilike(f"%{query}%"),
                User.user_name.ilike(f"%{query}%")
                )).all()

        sub_results = Subject.query.filter(
            Subject.sub_name.ilike(f"%{query}%")).all()

        chap_results = Chapter.query.filter(
            Chapter.chap_name.ilike(f"%{query}%")).all()

        quiz_results = Quiz.query.filter(
            Quiz.qz_name.ilike(f"%{query}%")).all()

        ques_results = Questions.query.filter(
            Questions.ques_stat.ilike(f"%{query}%")).all()

    return render_template('admin_search.html', us=us, query=query, users=user_results, subjects=sub_results, chapters=chap_results, quizzes=quiz_results, questions=ques_results)









# FINAL THING TO DO : -----> Summary Charts of Admin & User









@app.route('/user_summary/<id>', methods=['GET', 'POST'])
def user_summary(id):
    if request.method=='GET':
        u_id = int(id)

        user = User.query.filter_by(id=u_id).first()

        data = db.session.query(
            Subject.sub_name.label('sub_name'),
            db.func.count(Quiz.qz_id).label('quiz_atmpt'),
            db.func.max(Scores.total_sc).label('high_score')
            ).join(Chapter, Quiz.ch_id == Chapter.chap_id) \
                .join(Subject, Chapter.subject_id == Subject.sub_id) \
                    .join(Scores, Scores.quiz_id == Quiz.qz_id) \
                        .filter(Scores.uu_id == u_id) \
                            .group_by(Subject.sub_name) \
                                .all()
        
        return render_template('user_summary.html', data = data, user = user)












@app.route('/summary/<id>', methods=['GET', 'POST'])
def summary(id):
    if request.method=='GET':
        
        user = User.query.filter_by(id = int(id)).first()

        sub_top_sc = db.session.query(
        Subject.sub_name.label('sub_name'),
        db.func.max(Scores.total_sc).label('top_sc'),
        ).join(Chapter, Chapter.subject_id == Subject.sub_id) \
            .join(Quiz, Quiz.ch_id == Chapter.chap_id) \
                .join(Scores, Scores.quiz_id == Quiz.qz_id) \
                    .group_by(Subject.sub_name) \
                        .all()

        sub_user_atmpt = db.session.query(
            Subject.sub_name.label('subject_name'),
            db.func.count(db.distinct(Scores.uu_id)).label('user_attempts')
            ).join(Chapter, Chapter.subject_id == Subject.sub_id) \
                .join(Quiz, Quiz.ch_id == Chapter.chap_id) \
                    .join(Scores, Scores.quiz_id == Quiz.qz_id) \
                        .group_by(Subject.sub_name) \
                            .all()
        
        return render_template('admin_summary.html', sub_top_sc=sub_top_sc, sub_user_atmpt=sub_user_atmpt, user=user)












@app.route('/mail_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method=='GET':
        return render_template('mail_password.html')
    
    if request.method=='POST':
        mail = request.form.get('user_name')

        # Check if the user exists in the database
        user = User.query.filter_by(user_name = mail).first()
        if user:
            return redirect('/reset_password/'+mail)
        else:
            return "Email not found! Kindly Register..."
        


@app.route('/reset_password/<mail>', methods=['GET', 'POST'])
def reset_password(mail):
    if request.method=='GET':
        return render_template('reset_password.html')
    
    if request.method=='POST':
        new_pass = request.form.get('password')

        # Check if the user exists in the database
        user = User.query.filter_by(user_name = mail).first()
        if user:
            user.password = new_pass
            db.session.commit()
            return render_template('password_success.html')
        else:
            return "User not found! Kindly Register..."




if __name__ == '__main__':
    app.run(debug=True)