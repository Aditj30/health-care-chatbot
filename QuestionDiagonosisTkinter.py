
# Importing the libraries
from tkinter import *
from tkinter import messagebox                           
import os            
import webbrowser

import numpy as np
import pandas as pd
# UI Theme Configuration (Premium Dark Theme)
BG_COLOR = "#0F172A"       # Deep Slate Blue/Gray
CARD_COLOR = "#1E293B"     # Slightly lighter Slate for container surfaces
TEXT_PRIMARY = "#F8FAFC"   # Crisp Off-White
TEXT_MUTED = "#94A3B8"     # Soft Gray for secondary labels/descriptions
ACCENT_COLOR = "#0E7490"   # Deep Cyan / Teal for positive action/highlights
ACCENT_HOVER = "#0891B2"   # Lighter Cyan for hover effects
SECONDARY_COLOR = "#334155"# Steel Gray for secondary actions/neutral buttons
SECONDARY_HOVER = "#475569"# Lighter Steel Gray for secondary hover
DANGER_COLOR = "#B91C1C"   # Deep Red for warning/logout if needed
DANGER_HOVER = "#DC2626"   # Lighter Red hover
ENTRY_BG = "#1E293B"       # Entry widget background
BORDER_COLOR = "#334155"   # Subtle border color

FONT_TITLE = ("Segoe UI", 16, "bold")
FONT_SUBTITLE = ("Segoe UI", 12, "bold")
FONT_BODY = ("Segoe UI", 11)
FONT_BODY_BOLD = ("Segoe UI", 11, "bold")
FONT_BUTTON = ("Segoe UI", 10, "bold")
FONT_QUESTION = ("Segoe UI", 13, "italic")
FONT_DIAGNOSIS = ("Segoe UI", 11)

# Helper function to bind hover events to buttons
def bind_hover(widget, normal_bg, hover_bg):
    widget.bind("<Enter>", lambda e: widget.config(bg=hover_bg))
    widget.bind("<Leave>", lambda e: widget.config(bg=normal_bg))

def format_symptom_name(name):
    clean = name.replace('_', ' ')
    return clean.strip().capitalize()

def format_question(symptom):
    symptom_clean = symptom.replace('_', ' ').strip()
    return f"Are you experiencing {symptom_clean}?"

class HyperlinkManager:
      
    def __init__(self, text):
        self.text = text
        self.text.tag_config("hyper", foreground="#38BDF8", underline=1)
        self.text.tag_bind("hyper", "<Enter>", self._enter)
        self.text.tag_bind("hyper", "<Leave>", self._leave)
        self.text.tag_bind("hyper", "<Button-1>", self._click)

        self.reset()

    def reset(self):
        self.links = {}

    def add(self, action):
        # add an action to the manager.  returns tags to use in
        # associated text widget
        tag = "hyper-%d" % len(self.links)
        self.links[tag] = action
        return "hyper", tag

    def _enter(self, event):
        self.text.config(cursor="hand2")

    def _leave(self, event):
        self.text.config(cursor="")

    def _click(self, event):
        for tag in self.text.tag_names(CURRENT):
            if tag[:6] == "hyper-":
                self.links[tag]()
                return

# Importing the dataset
training_dataset = pd.read_csv('Training.csv')
test_dataset = pd.read_csv('Testing.csv')

# Slicing and Dicing the dataset to separate features from predictions
X = training_dataset.iloc[:, 0:132].values
Y = training_dataset.iloc[:, -1].values

# Dimensionality Reduction for removing redundancies
dimensionality_reduction = training_dataset.groupby(training_dataset['prognosis']).max(numeric_only=True)

# Encoding String values to integer constants
from sklearn.preprocessing import LabelEncoder
labelencoder = LabelEncoder()
y = labelencoder.fit_transform(Y)

# Splitting the dataset into training set and test set
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size = 0.25, random_state = 0)

# Implementing the Decision Tree Classifier
from sklearn.tree import DecisionTreeClassifier
classifier = DecisionTreeClassifier()
classifier.fit(X_train, y_train)

# Saving the information of columns
cols     = training_dataset.columns
cols     = cols[:-1]

# Checking the Important features
importances = classifier.feature_importances_
indices = np.argsort(importances)[::-1]
features = cols

# Implementing the Visual Tree
from sklearn.tree import _tree

# Method to simulate the working of a Chatbot by extracting and formulating questions
def print_disease(node):
        #print(node)
        node = node[0]
        #print(len(node))
        val  = node.nonzero() 
        #print(val)
        disease = labelencoder.inverse_transform(val[0])
        return disease
def recurse(node, depth):
            global val,ans
            global tree_,feature_name,symptoms_present
            indent = "  " * depth
            if tree_.feature[node] != _tree.TREE_UNDEFINED:
                name = feature_name[node]
                threshold = tree_.threshold[node]
                yield format_question(name)
                
#                ans = input()
                ans = ans.lower()
                if ans == 'yes':
                    val = 1
                else:
                    val = 0
                if  val <= threshold:
                    yield from recurse(tree_.children_left[node], depth + 1)
                else:
                    symptoms_present.append(name)
                    yield from recurse(tree_.children_right[node], depth + 1)
            else:
                present_disease = print_disease(tree_.value[node])[0]
                disease_clean = present_disease.strip()
               
                QuestionDigonosis.objRef.txtDigonosis.config(state="normal")
                QuestionDigonosis.objRef.txtDigonosis.insert(END, f"Diagnosis: {disease_clean}\n\n")                  
                
                red_cols = dimensionality_reduction.columns 
                symptoms_given = red_cols[dimensionality_reduction.loc[present_disease].values.nonzero()]
                
                symptoms_present_clean = [format_symptom_name(s) for s in symptoms_present]
                symptoms_present_str = ", ".join(symptoms_present_clean) if symptoms_present_clean else "None reported"
                QuestionDigonosis.objRef.txtDigonosis.insert(END, f"Your reported symptoms: {symptoms_present_str}\n")                  
                
                symptoms_expected_clean = [format_symptom_name(s) for s in symptoms_given]
                symptoms_expected_str = ", ".join(symptoms_expected_clean)
                QuestionDigonosis.objRef.txtDigonosis.insert(END, f"Common symptoms of {disease_clean}: {symptoms_expected_str}\n\n")                  
                
                confidence_level = (1.0*len(symptoms_present))/len(symptoms_given)
                confidence_pct = f"{confidence_level * 100:.1f}%"
                QuestionDigonosis.objRef.txtDigonosis.insert(END, f"Confidence Level: {confidence_pct}\n\n")                  
                
                row = doctors[doctors['disease'] == present_disease]
                doc_name = row['name'].values[0]
                doc_link = row['link'].values[0]
                
                QuestionDigonosis.objRef.txtDigonosis.insert(END, "Recommended Specialist:\n")                  
                QuestionDigonosis.objRef.txtDigonosis.insert(END, f"Consult: {doc_name}\n")                  
                
                hyperlink = HyperlinkManager(QuestionDigonosis.objRef.txtDigonosis)
                link_text = f"Book Appointment with {doc_name}"
                def click1():
                    webbrowser.open_new(doc_link)
                QuestionDigonosis.objRef.txtDigonosis.insert(INSERT, link_text, hyperlink.add(click1))
                QuestionDigonosis.objRef.txtDigonosis.insert(END, "\n")
                
                QuestionDigonosis.objRef.txtDigonosis.config(state="disabled")
                yield "Diagnosis completed! Please review your results below."
        
def tree_to_code(tree, feature_names):
        global tree_,feature_name,symptoms_present
        tree_ = tree.tree_
        #print(tree_)
        feature_name = [
            feature_names[i] if i != _tree.TREE_UNDEFINED else "undefined!"
            for i in tree_.feature
        ]
        #print("def tree({}):".format(", ".join(feature_names)))
        symptoms_present = []   
#        recurse(0, 1)
    

def execute_bot():
#    print("Please reply with yes/Yes or no/No for the following symptoms")    
    tree_to_code(classifier,cols)



# This section of code to be run after scraping the data

# Map each disease to its corresponding specialization
disease_to_spec = {
    'Fungal infection': 'Dermatologist',
    'Allergy': 'Ear-Nose-Throat%20(ENT)%20Specialist',
    'GERD': 'General%20Physician',
    'Chronic cholestasis': 'General%20Physician',
    'Drug Reaction': 'Dermatologist',
    'Peptic ulcer diseae': 'General%20Physician',
    'AIDS': 'General%20Physician',
    'Diabetes ': 'General%20Physician',
    'Gastroenteritis': 'General%20Physician',
    'Bronchial Asthma': 'Ear-Nose-Throat%20(ENT)%20Specialist',
    'Hypertension ': 'General%20Physician',
    'Migraine': 'General%20Physician',
    'Cervical spondylosis': 'Ayurveda',
    'Paralysis (brain hemorrhage)': 'General%20Physician',
    'Jaundice': 'General%20Physician',
    'Malaria': 'General%20Physician',
    'Chicken pox': 'Dermatologist',
    'Dengue': 'General%20Physician',
    'Typhoid': 'General%20Physician',
    'hepatitis A': 'General%20Physician',
    'Hepatitis B': 'General%20Physician',
    'Hepatitis C': 'General%20Physician',
    'Hepatitis D': 'General%20Physician',
    'Hepatitis E': 'General%20Physician',
    'Alcoholic hepatitis': 'General%20Physician',
    'Tuberculosis': 'General%20Physician',
    'Common Cold': 'Ear-Nose-Throat%20(ENT)%20Specialist',
    'Pneumonia': 'General%20Physician',
    'Dimorphic hemmorhoids(piles)': 'Ayurveda',
    'Heart attack': 'General%20Physician',
    'Varicose veins': 'General%20Physician',
    'Hypothyroidism': 'General%20Physician',
    'Hyperthyroidism': 'General%20Physician',
    'Hypoglycemia': 'General%20Physician',
    'Osteoarthristis': 'Ayurveda',
    'Arthritis': 'Ayurveda',
    '(vertigo) Paroymsal  Positional Vertigo': 'Ear-Nose-Throat%20(ENT)%20Specialist',
    'Acne': 'Dermatologist',
    'Urinary tract infection': 'Gynecologist/Obstetrician',
    'Psoriasis': 'Dermatologist',
    'Impetigo': 'Dermatologist'
}

import urllib.parse

doc_dataset = pd.read_csv('doctors_dataset.csv', names = ['Name', 'Description'])
specialization_map = {}
for _, row_doc in doc_dataset.iterrows():
    name = row_doc['Name']
    url = row_doc['Description']
    if pd.isna(url):
        continue
    # Extract specialization parameter from URL query string
    parsed_url = urllib.parse.urlparse(url)
    query_params = urllib.parse.parse_qs(parsed_url.query)
    spec = query_params.get('specialization', ['General Physician'])[0]
    spec_clean = urllib.parse.unquote(spec).replace(' ', '%20')
    if spec_clean not in specialization_map:
        specialization_map[spec_clean] = []
    specialization_map[spec_clean].append((name, url))

# Build a mapped DataFrame where each disease gets a doctor of the correct specialization
doctors_list = []
for disease in dimensionality_reduction.index:
    spec = disease_to_spec.get(disease, 'General%20Physician')
    docs_in_spec = specialization_map.get(spec, specialization_map.get('General%20Physician', []))
    if not docs_in_spec:
        docs_in_spec = [(row['Name'], row['Description']) for _, row in doc_dataset.iterrows()]
    
    # Pick a doctor for this disease deterministically based on hash of disease name
    doc_idx = abs(hash(disease)) % len(docs_in_spec)
    doc_name, doc_link = docs_in_spec[doc_idx]
    doctors_list.append({'disease': disease, 'name': doc_name, 'link': doc_link})

doctors = pd.DataFrame(doctors_list)

record = doctors[doctors['disease'] == 'AIDS']
record['name']
record['link']




# Execute the bot and see it in Action
#execute_bot()


class QuestionDigonosis(Frame):
    objIter=None
    objRef=None
    def __init__(self,master=None):
        master.title("Question")
        # root.iconbitmap("")
        master.state("zoomed")
        master.configure(bg=BG_COLOR)
        QuestionDigonosis.objRef=self
        super().__init__(master=master, bg=BG_COLOR)
        self.createWidget()
        self.iterObj=None

    def createWidget(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(3, weight=3)

        self.lblQuestion=Label(self, text="Symptom Question", bg=BG_COLOR, fg=TEXT_MUTED, font=FONT_BODY_BOLD)
        self.lblQuestion.grid(row=0, column=0, padx=20, pady=(20, 5), sticky="w")

        self.lblDigonosis = Label(self, text="Diagnosis Results", bg=BG_COLOR, fg=TEXT_MUTED, font=FONT_BODY_BOLD)
        self.lblDigonosis.grid(row=2, column=0, padx=20, pady=(15, 5), sticky="w")

        # self.varQuestion=StringVar()
        self.txtQuestion = Text(self, width=100, height=4, font=FONT_QUESTION, bg=ENTRY_BG, fg=TEXT_PRIMARY,
                                insertbackground=TEXT_PRIMARY, relief="flat", highlightthickness=1,
                                highlightbackground=BORDER_COLOR, wrap="word")
        self.txtQuestion.grid(row=1, column=0, columnspan=2, padx=20, pady=(0, 10), sticky="nsew")
        self.txtQuestion.config(state="disabled")

        self.varDiagonosis=StringVar()
        self.txtDigonosis = Text(self, width=100, height=14, font=FONT_DIAGNOSIS, bg=ENTRY_BG, fg=TEXT_PRIMARY,
                                 insertbackground=TEXT_PRIMARY, relief="flat", highlightthickness=1,
                                 highlightbackground=BORDER_COLOR, wrap="word")
        self.txtDigonosis.grid(row=3, column=0, columnspan=2, padx=20, pady=(0, 15), sticky="nsew")
        self.txtDigonosis.config(state="disabled")

        self.btnNo=Button(self, text="No", font=FONT_BUTTON, bg=SECONDARY_COLOR, fg=TEXT_PRIMARY,
                          activebackground=SECONDARY_HOVER, activeforeground=TEXT_PRIMARY,
                          relief="flat", bd=0, width=15, height=2, command=self.btnNo_Click)
        self.btnNo.grid(row=4, column=0, padx=(20, 10), pady=(10, 20), sticky="w")
        bind_hover(self.btnNo, SECONDARY_COLOR, SECONDARY_HOVER)

        self.btnYes = Button(self, text="Yes", font=FONT_BUTTON, bg=ACCENT_COLOR, fg=TEXT_PRIMARY,
                           activebackground=ACCENT_HOVER, activeforeground=TEXT_PRIMARY,
                           relief="flat", bd=0, width=15, height=2, command=self.btnYes_Click)
        self.btnYes.grid(row=4, column=0, padx=(10, 20), pady=(10, 20), sticky="e")
        bind_hover(self.btnYes, ACCENT_COLOR, ACCENT_HOVER)

        self.btnClear = Button(self, text="Clear Logs", font=FONT_BUTTON, bg=SECONDARY_COLOR, fg=TEXT_PRIMARY,
                             activebackground=SECONDARY_HOVER, activeforeground=TEXT_PRIMARY,
                             relief="flat", bd=0, width=15, height=2, command=self.btnClear_Click)
        self.btnClear.grid(row=4, column=1, padx=(20, 10), pady=(10, 20), sticky="w")
        bind_hover(self.btnClear, SECONDARY_COLOR, SECONDARY_HOVER)

        self.btnStart = Button(self, text="Start Diagnosis", font=FONT_BUTTON, bg=ACCENT_COLOR, fg=TEXT_PRIMARY,
                             activebackground=ACCENT_HOVER, activeforeground=TEXT_PRIMARY,
                             relief="flat", bd=0, width=15, height=2, command=self.btnStart_Click)
        self.btnStart.grid(row=4, column=1, padx=(10, 20), pady=(10, 20), sticky="e")
        bind_hover(self.btnStart, ACCENT_COLOR, ACCENT_HOVER)
    def btnNo_Click(self):
        global val,ans
        if QuestionDigonosis.objIter is None:
            messagebox.showwarning("Warning", "Please click Start to begin the diagnosis first.")
            return
        ans='no'
        try:
            str1=QuestionDigonosis.objIter.__next__()
            self.txtQuestion.config(state="normal")
            self.txtQuestion.delete(0.0,END)
            self.txtQuestion.insert(END,str1+"\n")
            self.txtQuestion.config(state="disabled")
        except StopIteration:
            messagebox.showinfo("Done", "Diagnosis is complete. Click Start to begin a new check.")
        
    def btnYes_Click(self):
        global val,ans
        if QuestionDigonosis.objIter is None:
            messagebox.showwarning("Warning", "Please click Start to begin the diagnosis first.")
            return
        ans='yes'
        self.txtDigonosis.config(state="normal")
        self.txtDigonosis.delete(0.0,END)
        self.txtDigonosis.config(state="disabled")
        try:
            str1=QuestionDigonosis.objIter.__next__()
            self.txtQuestion.config(state="normal")
            self.txtQuestion.delete(0.0,END)
            self.txtQuestion.insert(END,str1+"\n")
            self.txtQuestion.config(state="disabled")
        except StopIteration:
            messagebox.showinfo("Done", "Diagnosis is complete. Click Start to begin a new check.")
        
    def btnClear_Click(self):
        self.txtDigonosis.config(state="normal")
        self.txtQuestion.config(state="normal")
        self.txtDigonosis.delete(0.0,END)
        self.txtQuestion.delete(0.0,END)
        self.txtDigonosis.config(state="disabled")
        self.txtQuestion.config(state="disabled")
        QuestionDigonosis.objIter = None
    def btnStart_Click(self):
        execute_bot()
        self.txtDigonosis.config(state="normal")
        self.txtQuestion.config(state="normal")
        self.txtDigonosis.delete(0.0,END)
        self.txtQuestion.delete(0.0,END)
        self.txtDigonosis.insert(END,"Please Click on Yes or No for the Above symptoms in Question")                  
        self.txtDigonosis.config(state="disabled")
        QuestionDigonosis.objIter=recurse(0, 1)
        try:
            str1=QuestionDigonosis.objIter.__next__()
            self.txtQuestion.insert(END,str1+"\n")
        except StopIteration:
            pass
        self.txtQuestion.config(state="disabled")


class MainForm(Frame):
    main_Root = None
    def destroyPackWidget(self, parent):
        for e in parent.pack_slaves():
            e.destroy()
    def __init__(self, master=None):
        MainForm.main_Root = master
        master.configure(bg=BG_COLOR)
        super().__init__(master=master, bg=BG_COLOR)
        master.geometry("360x300")
        master.title("Account Login")
        self.createWidget()
    def createWidget(self):
        self.lblMsg=Label(self, text="Health Care Chatbot", bg=BG_COLOR, fg=TEXT_PRIMARY, font=FONT_TITLE)
        self.lblMsg.pack(pady=(30, 20))
        
        self.btnLogin=Button(self, text="Login", font=FONT_BUTTON, bg=ACCENT_COLOR, fg=TEXT_PRIMARY,
                             activebackground=ACCENT_HOVER, activeforeground=TEXT_PRIMARY,
                             relief="flat", bd=0, width=24, height=2, command = self.lblLogin_Click)
        self.btnLogin.pack(pady=10)
        bind_hover(self.btnLogin, ACCENT_COLOR, ACCENT_HOVER)
        
        self.btnRegister=Button(self, text="Register", font=FONT_BUTTON, bg=SECONDARY_COLOR, fg=TEXT_PRIMARY,
                                activebackground=SECONDARY_HOVER, activeforeground=TEXT_PRIMARY,
                                relief="flat", bd=0, width=24, height=2, command = self.btnRegister_Click)
        self.btnRegister.pack(pady=10)
        bind_hover(self.btnRegister, SECONDARY_COLOR, SECONDARY_HOVER)
        
    def lblLogin_Click(self):
        self.destroyPackWidget(MainForm.main_Root)
        frmLogin=Login(MainForm.main_Root)
        frmLogin.pack(fill="both", expand=True)
    def btnRegister_Click(self):
        self.destroyPackWidget(MainForm.main_Root)
        frmSignUp = SignUp(MainForm.main_Root)
        frmSignUp.pack(fill="both", expand=True)



        
class Login(Frame):
    main_Root=None
    def destroyPackWidget(self,parent):
        for e in parent.pack_slaves():
            e.destroy()
    def __init__(self, master=None):
        Login.main_Root=master
        master.configure(bg=BG_COLOR)
        super().__init__(master=master, bg=BG_COLOR)
        master.title("Login")
        master.geometry("360x340")
        self.createWidget()
    def createWidget(self):
        self.lblMsg=Label(self, text="Login to Your Account", bg=BG_COLOR, fg=TEXT_PRIMARY, font=FONT_SUBTITLE)
        self.lblMsg.pack(pady=(25, 15))
        
        self.username=Label(self, text="Username", bg=BG_COLOR, fg=TEXT_MUTED, font=FONT_BODY)
        self.username.pack(anchor="w", padx=40, pady=(5, 2))
        self.username_verify = StringVar()
        self.username_login_entry = Entry(self, textvariable=self.username_verify, font=FONT_BODY,
                                          bg=ENTRY_BG, fg=TEXT_PRIMARY, insertbackground=TEXT_PRIMARY,
                                          relief="flat", highlightthickness=1,
                                          highlightbackground=BORDER_COLOR, highlightcolor=ACCENT_COLOR)
        self.username_login_entry.pack(fill="x", padx=40, ipady=4, pady=(0, 10))
        
        self.password=Label(self, text="Password", bg=BG_COLOR, fg=TEXT_MUTED, font=FONT_BODY)
        self.password.pack(anchor="w", padx=40, pady=(5, 2))
        self.password_verify = StringVar()
        self.password_login_entry = Entry(self, textvariable=self.password_verify, show='*', font=FONT_BODY,
                                          bg=ENTRY_BG, fg=TEXT_PRIMARY, insertbackground=TEXT_PRIMARY,
                                          relief="flat", highlightthickness=1,
                                          highlightbackground=BORDER_COLOR, highlightcolor=ACCENT_COLOR)
        self.password_login_entry.pack(fill="x", padx=40, ipady=4, pady=(0, 15))
        
        self.btnLogin=Button(self, text="Login", font=FONT_BUTTON, bg=ACCENT_COLOR, fg=TEXT_PRIMARY,
                             activebackground=ACCENT_HOVER, activeforeground=TEXT_PRIMARY,
                             relief="flat", bd=0, height=2, command=self.btnLogin_Click)
        self.btnLogin.pack(fill="x", padx=40, pady=10)
        bind_hover(self.btnLogin, ACCENT_COLOR, ACCENT_HOVER)
        
    def btnLogin_Click(self):
        username1 = self.username_login_entry.get()
        password1 = self.password_login_entry.get()
        
        if not username1:
            messagebox.showinfo("Failure", "Username cannot be empty")
            return
        
        os.makedirs("users", exist_ok=True)
        user_file = os.path.join("users", username1)
        
        if os.path.exists(user_file):
            file1 = open(user_file, "r")
            verify = file1.read().splitlines()
            file1.close()
            if len(verify) >= 2 and verify[1] == password1:
                messagebox.showinfo("Sucess","Login Successful")
                self.destroyPackWidget(Login.main_Root)
                frmQuestion = QuestionDigonosis(Login.main_Root)
                frmQuestion.pack(fill="both", expand=True)
            else:
                messagebox.showinfo("Failure", "Login Details are wrong try again")
        else:
            messagebox.showinfo("Failure", "User not found try from another user\n or sign up for new user")


class SignUp(Frame):
    main_Root=None
    def destroyPackWidget(self,parent):
        for e in parent.pack_slaves():
            e.destroy()
    def __init__(self, master=None):
        SignUp.main_Root=master
        master.configure(bg=BG_COLOR)
        super().__init__(master=master, bg=BG_COLOR)
        master.title("Register")
        master.geometry("360x340")
        self.createWidget()
    def createWidget(self):
        self.lblMsg=Label(self, text="Create a New Account", bg=BG_COLOR, fg=TEXT_PRIMARY, font=FONT_SUBTITLE)
        self.lblMsg.pack(pady=(25, 15))
        
        self.username_lable = Label(self, text="Username", bg=BG_COLOR, fg=TEXT_MUTED, font=FONT_BODY)
        self.username_lable.pack(anchor="w", padx=40, pady=(5, 2))
        self.username = StringVar()
        self.username_entry = Entry(self, textvariable=self.username, font=FONT_BODY,
                                    bg=ENTRY_BG, fg=TEXT_PRIMARY, insertbackground=TEXT_PRIMARY,
                                    relief="flat", highlightthickness=1,
                                    highlightbackground=BORDER_COLOR, highlightcolor=ACCENT_COLOR)
        self.username_entry.pack(fill="x", padx=40, ipady=4, pady=(0, 10))

        self.password_lable = Label(self, text="Password", bg=BG_COLOR, fg=TEXT_MUTED, font=FONT_BODY)
        self.password_lable.pack(anchor="w", padx=40, pady=(5, 2))
        self.password = StringVar()
        self.password_entry = Entry(self, textvariable=self.password, show='*', font=FONT_BODY,
                                    bg=ENTRY_BG, fg=TEXT_PRIMARY, insertbackground=TEXT_PRIMARY,
                                    relief="flat", highlightthickness=1,
                                    highlightbackground=BORDER_COLOR, highlightcolor=ACCENT_COLOR)
        self.password_entry.pack(fill="x", padx=40, ipady=4, pady=(0, 15))
        
        self.btnRegister=Button(self, text="Register", font=FONT_BUTTON, bg=ACCENT_COLOR, fg=TEXT_PRIMARY,
                                activebackground=ACCENT_HOVER, activeforeground=TEXT_PRIMARY,
                                relief="flat", bd=0, height=2, command=self.register_user)
        self.btnRegister.pack(fill="x", padx=40, pady=10)
        bind_hover(self.btnRegister, ACCENT_COLOR, ACCENT_HOVER)


    def register_user(self):
        username1 = self.username_entry.get()
        password1 = self.password_entry.get()
        
        if not username1:
            messagebox.showinfo("Failure", "Username cannot be empty")
            return
            
        import re
        if not re.match("^[a-zA-Z0-9_]+$", username1):
            messagebox.showinfo("Failure", "Username can only contain letters, numbers, and underscores")
            return
            
        os.makedirs("users", exist_ok=True)
        user_file = os.path.join("users", username1)
        
        file = open(user_file, "w")
        file.write(username1 + "\n")
        file.write(password1)
        file.close()
        
        self.destroyPackWidget(SignUp.main_Root)
        
        self.lblSucess=Label(SignUp.main_Root, text="Registration Success!", bg=BG_COLOR, fg="#10B981", font=FONT_SUBTITLE)
        self.lblSucess.pack(pady=(50, 20))
        
        self.btnSucess=Button(SignUp.main_Root, text="Proceed to Diagnosis", font=FONT_BUTTON, bg=ACCENT_COLOR, fg=TEXT_PRIMARY,
                              activebackground=ACCENT_HOVER, activeforeground=TEXT_PRIMARY,
                              relief="flat", bd=0, width=24, height=2, command=self.btnSucess_Click)
        self.btnSucess.pack(pady=10)
        bind_hover(self.btnSucess, ACCENT_COLOR, ACCENT_HOVER)
        
    def btnSucess_Click(self):
        self.destroyPackWidget(SignUp.main_Root)
        frmQuestion = QuestionDigonosis(SignUp.main_Root)
        frmQuestion.pack(fill="both", expand=True)



root = Tk()

frmMainForm=MainForm(root)
frmMainForm.pack()
root.mainloop()


