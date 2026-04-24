# CyberGuard: Cyberbullying Detection System Report

## 1. INTRODUCTION
### 1.1 SYNOPSIS
CyberGuard is an advanced web-based application designed to detect and mitigate online harassment and cyberbullying. Leveraging Natural Language Processing (NLP) and Machine Learning (ML) techniques, specifically the Multinomial Naive Bayes algorithm, the system analyzes text to classify it into categories such as Safe, Offensive Language, Harassment, Hate Speech, and Threats. 

### 1.1.1 MODULES
*   **Authentication Module:** Handles secure user registration and login.
*   **Real-time Analysis Module:** Uses NLP to analyze user-inputted text or social media feeds instantly.
*   **Dashboard Module:** Provides users with a summary of their scan history, linked accounts, and safety status.
*   **Social Integration Module:** Facilitates the linking of platforms like YouTube, Instagram, and X (Twitter) for live monitoring.
*   **Support & Reporting Hub:** An AI-driven interface offering empathetic advice and a structured 7-step guide for reporting incidents.
*   **Admin Module:** Allows administrators to view overall system statistics, latest detections, and word frequencies.

### 1.2 ABOUT THE PROJECT
The internet has become a breeding ground for toxic behavior. This project aims to create a safer digital environment by providing a proactive tool that not only detects harmful language but also educates users and supports victims. By integrating directly with social platforms, CyberGuard offers a comprehensive shield against modern digital threats.

### 1.3 OVERVIEW
The system is built on a robust Flask (Python) backend, utilizing an SQLite database for data persistence. The frontend is crafted using HTML5, CSS3, and JavaScript, ensuring a responsive and premium user experience. The core detection engine employs customized NLP rules combined with a trained ML model to achieve high accuracy, even accounting for sarcasm and negated phrases.

---

## 2. REQUIREMENT ANALYSIS
### 2.1 PROBLEM DEFINITION
Cyberbullying is a pervasive issue causing significant psychological harm. Current social media platforms often rely on reactive reporting mechanisms. There is a critical need for a proactive, intelligent system that can identify harmful content in real-time, warn offenders, and guide victims on how to respond.

### 2.2 SOFTWARE DEVELOPMENT MODEL
#### 2.2.1 WATERFALL MODEL
Given the clearly defined requirements and the structured nature of the academic/project environment, the Waterfall model was adopted. This sequential design process allowed for systematic progression through conception, initiation, analysis, design, construction, testing, deployment, and maintenance.

### 2.3 REQUIREMENT ANALYSIS
The system requires a fast, reliable text processing engine. It needs to handle potentially large volumes of text data, require secure storage for user credentials and social OAuth tokens, and offer an intuitive UI that does not overwhelm users in distress.

### 2.4 REQUIREMENT SPECIFICATION
#### 2.4.1 PROPOSED SYSTEM
The proposed system, CyberGuard, intercepts or receives text data, processes it through an NLP pipeline (cleaning, tokenization, TF-IDF vectorization), and classifies it. It then returns a structured response including the classification, reasoning, and actionable advice.

### 2.5 PROJECT PLANNING
The project was divided into core phases: Environment Setup, Database Schema Definition, ML Model Training, Backend Route Development, Frontend UI/UX Integration, Social Media API Simulation, and final System Testing.

### 2.6 PROJECT SCHEDULLING
(This section typically includes a Gantt chart or timeline detailing the weeks spent on planning, design, coding, testing, and deployment).

### 2.7 FEASIBILITY STUDY
#### 2.7.1 ECONOMIC FEASIBILITY
The project uses open-source technologies (Python, Flask, SQLite, Scikit-Learn), making it highly economically feasible with near-zero initial software licensing costs.
#### 2.7.2 TECHNICAL FEASIBILITY
Technically feasible as the required ML libraries (Scikit-Learn) and web frameworks (Flask) are mature, well-documented, and capable of handling the computational load for text analysis.
#### 2.7.3 OPERATIONAL FEASIBILITY
The system is designed with an intuitive dashboard, requiring minimal technical expertise from end-users, ensuring high operational feasibility.
#### 2.7.4 BEHAVIOURAL FEASIBILITY
The integration of a supportive AI persona ensures the system interacts with users in a psychologically safe and empathetic manner.
#### 2.7.5 SCHEDULE FEASIBILITY
The scoped features were achievable within the standard development lifecycle utilizing rapid prototyping techniques.

---

## 3. SOFTWARE REQUIREMENT SPECIFICATION
### 3.1 INTRODUCTION
#### 3.1.1 PURPOSE
This Document outlines the hardware and software requirements, functional and non-functional requirements, and overall architecture of the CyberGuard system.
#### 3.1.2 SCOPE
The system encompasses user text analysis, social media API integration, reporting mechanisms, and support provisions. 
#### 3.1.3 DEFINITIONS, ACRONYMS AND ABBREVIATIONS
*   **NLP:** Natural Language Processing
*   **ML:** Machine Learning
*   **TF-IDF:** Term Frequency-Inverse Document Frequency
*   **OAuth:** Open Authorization
#### 3.1.4 OVERVIEW
The SRS details the specific technical parameters needed for the successful execution of the project.

### 3.2 OVERALL DESCRIPTION
#### 3.2.1 PRODUCT PERSPECTIVE
CyberGuard functions as a standalone web application, with potential future extensibility as a browser extension or direct social media app integration.
#### 3.2.2 PRODUCT FUNCTIONS
*   Text Sentiment & Emotion Analysis
*   Toxic Content Classification
*   Social Profile Attachment & Real-time Feed Scanning
*   Automated Support Chatbot
#### 3.2.3 USER CHARACTERISTICS
Target users include teenagers, young adults, parents, and community moderators seeking to monitor and protect digital spaces.
#### 3.2.4 CONSTRAINTS
*   Requires a stable internet connection.
*   ML prediction accuracy is dependent on the quality and diversity of the provided training data.
#### 3.2.5 ASSUMPTION AND DEPENDENCIES
*   Users have valid email addresses for registration.
*   Social Media APIs (or simulations) adhere to standard JSON response formats.

### 3.3 SPECIFIC REQUIREMENT
#### 3.3.1 EXTERNAL INTERFACES
The system interfaces with user browsers via HTTP/HTTPS and simulates connections to external platforms like YouTube and Instagram.
#### 3.3.2 LOGIN INTERFACES
Standard username/password authentication forms with validation.
#### 3.3.3 HARWARE INTERFACES
Accessible via any standard network-connected device (PC, Smartphone, Tablet).
#### 3.3.4 SOFTWARE INTERFACES
Interfaces securely with SQLite for data transactions and Scikit-Learn tools for ML model loading and execution.

### 3.4 FUNCTIONAL REQUIREMENTS
*   The system shall allow users to register and log in.
*   The system shall provide a text box for manual scan inputs.
*   The system shall categorize text and assign a confidence score.
*   The system shall maintain a history of scanned texts for each user.
*   The system shall allow linking of third-party social accounts.

### 3.5 NON-FUNCTIONAL REQUIREMENTS
*   **Performance:** Text classification must occur in under 1 second.
*   **Usability:** The UI must be responsive, accessible, and utilize modern design aesthetics (glassmorphism, clear typography).
*   **Security:** Passwords must be handled securely; tokens must not be exposed to the client-side unnecessarily.

---

## 4. SOFTWARE AND HARDWARE REQUIREMENT
### 4.1 SOFTWARE REQUIREMENT
#### 4.1.1 JAVASCRIPT
Used for dynamic frontend interactions, handling asynchronous API requests (AJAX/Fetch) to the Flask backend without reloading the page.
#### 4.1.2 DATABASE (SQLite)
Employed as the relational database management system to store user data, detection history, social tokens, and reported messages securely.
#### 4.1.3 PYTHON / FLASK
Python serves as the core programming language for the ML engine and backend logic. Flask is the lightweight WSGI web application framework routing requests and rendering templates.
#### 4.1.4 VISUAL STUDIO CODE
The primary Integrated Development Environment (IDE) used for coding, debugging, and version control.
#### 4.1.5 HTML/CSS
Used for structuring and styling the web interfaces, incorporating CSS variables, flexbox, and CSS Grid for layout management.

### 4.2 HARDWARE REQUIREMENT
*   **Processor:** Intel Core i3 or equivalent (minimum).
*   **RAM:** 4GB minimum (8GB recommended for ML training operations).
*   **Storage:** 200MB free disk space for application files and local database.
*   **Display:** Any modern display; UI is responsive from mobile to 4K desktop screens.

---

## 5. SYSTEM DESIGN
### 5.1 INTRODUCTION
The system architecture follows a Model-View-Controller (MVC) derived pattern, separating database logic (Models), User Interface (Views/Templates), and application logic (Flask Routes).

### 5.2 INPUT DESIGN
Forms are designed with clear labels, placeholder texts, and client-side validation using HTML5 attributes to ensure data integrity before submission.
#### 5.2.1 OBJECTIVES FOR INPUT DESIGN
To minimize user error, provide immediate feedback on invalid inputs, and secure the system against injection attacks via sanitization.

### 5.3 OUTPUT DESIGN
Outputs are categorized visually. For instance, classification badges use semantic colors (Red for Threats, Green for Safe) to allow users to quickly interpret the results of a scan or their dashboard metrics.

### 5.4 DATABASE DESIGN
Core tables include:
*   `users`: Stores credentials and roles.
*   `detection_history`: Logs text, classification, confidence, and timestamp.
*   `social_profiles`: Manages OAuth tokens and platform handles.
*   `social_comments`: Stores fetched comments and their individual threat levels.

### 5.5 DATA FLOW DIAGRAM
#### 5.5.1 COMPONENTS OF DATA FLOW DIAGRAM
Entities (Users, Admin), Processes (Analyze Text, Authenticate, Sync Feed), Data Stores (Database), and Data Flows (Text Input, Scan Result).
#### 5.5.2 DATA FLOW DIAGRAM FOR PROJECT
1. User provides Text -> 2. Text preprocessing -> 3. NLP Model Classification -> 4. Tone Analysis -> 5. Hybrid Rule Engine Override -> 6. Result stored in DB -> 7. Result displayed to User.

---

## 6. CODING
### 6.1 CODE SNIPPETS
*(Example code from your implementation)*
```python
# Text Analysis Route Example (app.py)
@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    text = data.get('text', '')
    text_vec = vectorizer.transform([text])
    prediction = model.predict(text_vec)[0]
    # Tone Analysis and DB constraints follow...
    return jsonify({'result': prediction})
```

---

## 7. SYSTEM TESTING
### 7.1 TESTING
Testing ensures the system behaves as expected under various conditions, confirming the ML model's accuracy and the backend's stability.

### 7.2 OBJECTIVES OF SYSTEM TESTING
To identify bugs, verify that all functional requirements are met, and assure that the user experience is smooth and error-free.

### 7.3 TYPES OF TESTING
#### 7.3.1 UNIT TESTING
Testing individual components, such as verifying the `analyze_advanced_tone()` function correctly identifies sarcasm based on test strings.
#### 7.3.2 INTEGRATION TESTING
Verifying that the Flask backend correctly inserts data generated by the ML model into the SQLite database (`DetectionHistory` linking properly to `User`).
#### 7.3.3 VALIDATION TESTING
Ensuring the system accepts correct login credentials and rejects invalid ones, and that route protection (decorators/session checks) functions correctly.
#### 7.3.4 OUTPUT TESTING
Checking that the UI correctly colors badges and displays tables according to the data received from the JSON API endpoints.

---

## 8. SYSTEM IMPLEMENTATION
Implementation involved setting up the Python environment, installing dependencies (flask, scikit-learn, numpy), initializing the database schema, seeding it with initial training data, and deploying the Flask application to a local WSGI server for demonstration.

---

## 9. SECURITY TECHNOLOGIES AND SECURITY
### 9.1 SYSTEM SECURITY
Protecting user data and ensuring the application cannot be leveraged maliciously.
#### 9.1.1 THREATS TO SYSTEM SECURITY
SQL Injection, Cross-Site Scripting (XSS), Unauthorized Access, and Data Breaches.

### 9.2 SECURITY POLICY
Least privilege principle applied. Only Admins can access full detection logs and user statistics. Standard users can only access their own history and linked platforms.

### 9.3 SYSTEM SECURITY MEASURES
*   **Parameterized Queries:** Handled automatically by SQLAlchemy ORM to prevent SQL injection.
*   **Session Management:** Secure Flask sessions used to track login state.
*   **Input Sanitization:** Performed prior to ML classification.

### 9.4 SECURITY
Further enhancements will include robust password hashing (e.g., bcrypt or Werkzeug security helpers) prior to production deployment.

---

## 10. FUTURE SCOPE OF THE PROJECT
### 10.1 FUTURE ENHANCEMENT
*   Integrating deep learning models (like Transformers/BERT) for higher contextual accuracy.
*   Building browser extensions (Chrome/Edge) to scan text automatically as the user browses the web.
*   Multi-language support expansion.
### 10.2 SOFTWARE SCOPE
The software has major commercial scope for deployment in educational institutions, within parental control suites, or as part of a social media platform's trust and safety backend.

---

## 11. CONCLUSION
The CyberGuard platform successfully demonstrates the feasibility and effectiveness of utilizing Machine Learning technologies to combat cyberbullying. By integrating real-time detection, social media monitoring, and an empathetic AI support system, the project provides a comprehensive, modern solution to a critical digital safety issue.

---

## 12. APPENDIX
### 12.1 SCREENSHOT
*(Include screenshots here of: The Home Page, Login Page, User Dashboard (showing Linked Platforms & Live Feed), Admin Dashboard, and the AI Support Hub).*

---

## 13. REFERENCES
1.  Python Software Foundation (Flask Documentation)
2.  Scikit-Learn Documentation (Multinomial Naive Bayes, TF-IDF)
3.  Lucide Icons for UI Elements
4.  Modern Web Design Practices (Glassmorphism UI/UX Guidelines)
