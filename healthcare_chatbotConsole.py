######## A Healthcare Domain Chatbot to simulate the predictions of a General Physician ########
######## A pragmatic Approach for Diagnosis ############

# Importing the libraries
import numpy as np
import pandas as pd

# Importing the dataset
training_dataset = pd.read_csv('Training.csv')
test_dataset = pd.read_csv('Testing.csv')

# Slicing and Dicing the dataset to separate features from predictions
X = training_dataset.iloc[:, 0:132].values
#print(X)
y = training_dataset.iloc[:, -1].values
#print(y)

# Dimensionality Reduction for removing redundancies
dimensionality_reduction = training_dataset.groupby(training_dataset['prognosis']).max(numeric_only=True)
#print(dimensionality_reduction)

# Encoding String values to integer constants
from sklearn.preprocessing import LabelEncoder
labelencoder = LabelEncoder()
y = labelencoder.fit_transform(y)
#print(y)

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
def execute_bot():

    print("Please reply with yes/Yes or no/No for the following symptoms") 
    def print_disease(node):
        #print(node)
        node = node[0]
        #print(len(node))
        val  = node.nonzero() 
        #print(val)
        disease = labelencoder.inverse_transform(val[0])
        return disease
    def tree_to_code(tree, feature_names):
        tree_ = tree.tree_
        #print(tree_)
        feature_name = [
            feature_names[i] if i != _tree.TREE_UNDEFINED else "undefined!"
            for i in tree_.feature
        ]
        #print("def tree({}):".format(", ".join(feature_names)))
        symptoms_present = []
        def recurse(node, depth):
            indent = "  " * depth
            if tree_.feature[node] != _tree.TREE_UNDEFINED:
                name = feature_name[node]
                threshold = tree_.threshold[node]
                print(name + " ?")
                ans = input()
                ans = ans.lower()
                if ans == 'yes':
                    val = 1
                else:
                    val = 0
                if  val <= threshold:
                    recurse(tree_.children_left[node], depth + 1)
                else:
                    symptoms_present.append(name)
                    recurse(tree_.children_right[node], depth + 1)
            else:
                present_disease = print_disease(tree_.value[node])
                print( "You may have " +  str(present_disease[0]) )
                print()
                red_cols = dimensionality_reduction.columns 
                symptoms_given = red_cols[dimensionality_reduction.loc[present_disease].values[0].nonzero()]
                print("symptoms present  " + str(list(symptoms_present)))
                print()
                print("symptoms given "  +  str(list(symptoms_given)) )  
                print()
                confidence_level = (1.0*len(symptoms_present))/len(symptoms_given)
                print("confidence level is " + str(confidence_level))
                print()
                print('The model suggests:')
                print()
                row = doctors[doctors['disease'] == present_disease[0]]
                print('Consult ', str(row['name'].values))
                print()
                print('Visit ', str(row['link'].values))
                #print(present_disease[0])
                
    
        recurse(0, 1)
    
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
execute_bot()














































