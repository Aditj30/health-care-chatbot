# 🩺 HealthCare Chatbot & Diagnostic Assistant

An intelligent, interactive healthcare assistant powered by Machine Learning (Decision Tree Classifier) that predicts potential diseases based on user symptoms, calculates confidence metrics, and recommends specialized doctors with direct booking links.

---

## 🌟 Features

- **Machine Learning Core**: Trains a `DecisionTreeClassifier` on 132 distinct symptoms to predict 41 different diseases.
- **Dynamic Interactive Diagnostic Flow**: Traverses the decision tree step-by-step, asking the user questions about symptoms in real-time.
- **Confidence Level Metric**: Computes diagnosis confidence by comparing reported symptoms to the expected symptoms of the predicted disease.
- **Doctor Recommendation & Appointment Booking**: Recommends a specialist matching the diagnosis (Dermatologist, ENT, General Physician, Gynecologist, Ayurveda, etc.) and provides clickable links to book appointments.
- **Secure Local Authentication**: Integrated login and registration system with user records stored securely in a local `users/` directory.
- **Premium User Interface**: Modern Dark Theme GUI built using `tkinter` with responsive button hover effects and scrollable formatted text logs.
- **Dual Interfaces**: Fully functional GUI (Tkinter) and CLI/Console mode.

---

## 📂 Project Structure

- **`QuestionDiagonosisTkinter.py`**: The main GUI application featuring account registration, login, and the interactive graphical chatbot dashboard.
- **`healthcare_chatbotConsole.py`**: A console-based terminal interface for diagnostic traversal.
- **`newlogin.py`**: Alternative standalone prototype for the Tkinter login/signup flow.
- **`Training.csv`**: Training dataset containing 4920 entries of 41 diseases and 132 symptoms.
- **`Testing.csv`**: Testing dataset containing 42 entries for model evaluation.
- **`doctors_dataset.csv`**: Doctor database containing profile links from Practo, parsed dynamically to categorize doctors by specialty.
- **`.gitignore`**: Excludes temporary caches (`__pycache__/`) and local user credentials (`users/`) from version control.

---

## 🛠️ Installation & Setup

### Prerequisites
Make sure you have Python 3.x installed on your system.

### Install Dependencies
Install the required packages using pip:

```bash
pip install numpy pandas scikit-learn matplotlib
```

*(Note: `tkinter` is included by default with most Python installations. If you are on Linux and it is missing, install it via `sudo apt-get install python3-tk`.)*

### Run the Application

#### 1. GUI Mode (Recommended)
To run the full-featured, dark-themed GUI application:
```bash
python QuestionDiagonosisTkinter.py
```

#### 2. Console Mode
To run the terminal-based interactive chatbot:
```bash
python healthcare_chatbotConsole.py
```

---

## 🧠 Technical Workflow

1. **Dataset Ingestion**: The system loads the training dataset (`Training.csv`) consisting of symptom columns and a prognosis column.
2. **Model Training**: It splits features and labels, applies `LabelEncoder` to prognosis values, and trains a `DecisionTreeClassifier` (using `scikit-learn`).
3. **Traversal Algorithm**:
   - The interactive flow starts at the root node.
   - At each decision node, the bot asks the user if they experience the split feature (symptom).
   - Based on 'Yes' or 'No', it traverses left or right in the tree.
   - Once a leaf node is reached, the prognosis is determined.
4. **Confidence Computation**:
   $$\text{Confidence Level} = \frac{\text{Number of Reported Symptoms}}{\text{Number of Common Symptoms of the Predicted Disease}}$$
5. **Doctor Referral**:
   - Doctors are parsed from `doctors_dataset.csv`.
   - The script matches the predicted disease to a specialization (e.g. `GERD` $\rightarrow$ `General Physician`, `Acne` $\rightarrow$ `Dermatologist`).
   - A doctor is selected and a clickable hyperlink to book an appointment on Practo is shown.


