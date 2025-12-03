from flask import Flask,render_template, request, session, flash
import mysql.connector
import numpy as np

db = mysql.connector.connect(
    user="root",
    password="",
    port='3306',
    database='disease')


cur=db.cursor()

app=Flask(__name__)

app.secret_key="CBJcb786874wrf78chdchsdcv"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/userhome')
def userhome():
    return render_template('userhome.html')

@app.route('/login',methods=['POST','GET'])
def login():
    if request.method=='POST':
        useremail=request.form['useremail']
        session['useremail']=useremail
        userpassword=request.form['userpassword']
        sql="select * from user where Email='%s' and Password='%s'"%(useremail,userpassword)
        cur.execute(sql)
        data=cur.fetchall()
        db.commit()
        if data ==[]:
            msg="user Credentials Are not valid"
            return render_template("login.html",name=msg)
        else:
            return render_template("userhome.html",myname=data[0][0])
    return render_template('login.html')

@app.route('/registration',methods=["POST","GET"])
def registration():
    if request.method=='POST':
        username=request.form['username']
        useremail = request.form['useremail']
        userpassword = request.form['userpassword']
        conpassword = request.form['conpassword']
        Age = request.form['Age']
        contact = request.form['contact']
        if userpassword == conpassword:
            sql="select * from user where Email='%s' and Password='%s'"%(useremail,userpassword)
            cur.execute(sql)
            data=cur.fetchall()
            db.commit()
            print(data)
            if data==[]:
                
                sql = "insert into user(Name,Email,Password,Age,Mob)values(%s,%s,%s,%s,%s)"
                val=(username,useremail,userpassword,Age,contact)
                cur.execute(sql,val)
                db.commit()
                flash("Registered successfully","success")
                return render_template("login.html")
            else:
                flash("Details are invalid","warning")
                return render_template("registration.html")
        else:
            flash("Password doesn't match", "warning")
            return render_template("registration.html")
    return render_template('registration.html')

import joblib

@app.route('/diabetes', methods=['POST', 'GET'])
def diabetes():
    if request.method == 'POST':
        
        Pregnancies = float(request.form['Pregnancies'])
        Glucose = float(request.form['Glucose'])
        BloodPressure = float(request.form['BloodPressure'])
        SkinThickness = float(request.form['SkinThickness'])
        Insulin = float(request.form['Insulin'])
        BMI = float(request.form['BMI'])
        DiabetesPedigreeFunction = float(request.form['DiabetesPedigreeFunction'])
        Age = float(request.form['Age'])
        # Prepare input for prediction
        input_features = [[Pregnancies, Glucose, BloodPressure, SkinThickness, Insulin, BMI, DiabetesPedigreeFunction, Age]]
        input_array = np.array(input_features).reshape(1, -1)
        print(input_features)
        # Load model
        loaded_model = joblib.load('gradient_boost_model.pkl')
        # Predict
        result = loaded_model.predict(input_array)
        print(result)
        # Set message and color
        if result == 0:
            msg = "The Person has NO Diabetes"
        else:
            msg = "The Person has Diabetes"

        return render_template('diabetes.html', msg=msg)

    return render_template('diabetes.html')

@app.route('/breast_cancer', methods=['GET', 'POST'])
def breast_cancer():
    if request.method == "POST":
        # Extract the 12 required inputs from the form
        radius_mean = float(request.form['radius_mean'])
        perimeter_mean = float(request.form['perimeter_mean'])
        area_mean = float(request.form['area_mean'])
        compactness_mean = float(request.form['compactness_mean'])
        concavity_mean = float(request.form['concavity_mean'])
        concave_points_mean = float(request.form['concave points_mean'])
        radius_worst = float(request.form['radius_worst'])
        perimeter_worst = float(request.form['perimeter_worst'])
        area_worst = float(request.form['area_worst'])
        compactness_worst = float(request.form['compactness_worst'])
        concavity_worst = float(request.form['concavity_worst'])
        concave_points_worst = float(request.form['concave points_worst'])

        # Create input feature list
        features = [
            radius_mean, perimeter_mean, area_mean,
            compactness_mean, concavity_mean, concave_points_mean,
            radius_worst, perimeter_worst, area_worst,
            compactness_worst, concavity_worst, concave_points_worst
        ]

        print("Input features:", features)

        # Load XGBoost model
        import pickle
        with open('xgboost_model_breast.pkl', 'rb') as file:
            model = pickle.load(file)

        # Make prediction
        prediction = model.predict([features])[0]

        # Message + Color
        if prediction == 0:
            msg = "The tumor is likely <strong>Benign</strong> (Non-Cancerous)"
            msg_color = "green"
        else:
            msg = "The tumor is likely <strong>Malignant</strong> (Cancerous)"
            msg_color = "red"

        return render_template("breast_cancer.html", msg=msg, msg_color=msg_color)

    return render_template("breast_cancer.html")


# Load the pre-trained model
model = joblib.load('stacking_model.pkl')

@app.route('/liver', methods=['POST', 'GET'])
def liver():
    if request.method == "POST":
        # Get form values
        Age = float(request.form['Age'])
        Gender = float(request.form['Gender'])
        Total_Bilirubin = float(request.form['Total_Bilirubin'])
        Direct_Bilirubin = float(request.form['Direct_Bilirubin'])
        Alkaline_Phosphotase = float(request.form['Alkaline_Phosphotase'])
        Alamine_Aminotransferase = float(request.form['Alamine_Aminotransferase'])
        Aspartate_Aminotransferase = float(request.form['Aspartate_Aminotransferase'])
        Total_Protiens = float(request.form['Total_Protiens'])
        Albumin = float(request.form['Albumin']) 
        Albumin_and_Globulin_Ratio = float(request.form['Albumin_and_Globulin_Ratio'])

        # Prepare input for prediction
        input_features = [
            Age, Gender, Total_Bilirubin, Direct_Bilirubin,
            Alkaline_Phosphotase, Alamine_Aminotransferase,
            Aspartate_Aminotransferase, Total_Protiens,
            Albumin, Albumin_and_Globulin_Ratio
        ]
        print("Input features:", input_features)
        input_array = np.array(input_features).reshape(1, -1)

        # Predict
        prediction = model.predict(input_array)
        print("Prediction array:", prediction)

        # Use np.argmax to determine the predicted class
        if np.argmax(prediction) == 0:  # Assuming 0 corresponds to liver disease
            msg = "The person is likely to have a liver disease."
            print("Prediction: 1 (Liver disease)")
        else:  # Non-liver disease predicted
            msg = "The person is not likely to have a liver disease."
            print("Prediction: 0 (Non-Liver)")

        # Return the message to the HTML page
        return render_template("liver.html", msg=msg)

    # Handle GET request to display the form
    return render_template("liver.html")


from tensorflow.keras.models import load_model

# Load the ANN model once
model = load_model('ann_model.h5')

@app.route('/kidney', methods=['POST', 'GET'])
def kidney():
    if request.method == "POST":
        try:
            sg = float(request.form['sg'])          # Specific Gravity
            al = float(request.form['al'])          # Albumin
            bgr = float(request.form['bgr'])        # Blood Glucose Random
            hemo = float(request.form['hemo'])      # Hemoglobin
            pcv = float(request.form['pcv'])        # Packed Cell Volume
            rc = float(request.form['rc'])          # Red Blood Cells
            htn = float(request.form['htn'])        # Hypertension (1 = yes, 0 = no)
            dm = float(request.form['dm'])          # Diabetes Mellitus (1 = yes, 0 = no)
            appet = float(request.form['appet'])    # Appetite (1 = good, 0 = poor)
            pe = float(request.form['pe'])          # Pedal Edema (1 = yes, 0 = no)

            # Combine into a 2D array
            input_data = np.array([[sg, al, bgr, hemo, pcv, rc, htn, dm, appet, pe]])

            # Predict
            prediction = model.predict(input_data)
            predicted_class = int(prediction[0][0] > 0.5)

            # Interpret prediction
            if predicted_class == 0:
                msg = 'The person has No Kidney Disease.'
            else:
                msg = 'The person is likely to have Kidney Disease.'

            return render_template("kidney.html", msg=msg)

        except Exception as e:
            return render_template("kidney.html", msg=f"Error: {str(e)}")

    return render_template("kidney.html")


if __name__=='__main__':
    app.run(debug=True)