# 🛡️ PhishGuard – AI-Powered Phishing Detection System

PhishGuard is an intelligent cybersecurity tool that detects phishing emails, SMS scams, and malicious URLs using **AI-based contextual analysis** instead of traditional rule-based or blocklist systems.

Built for the **Google Developer Groups Hackathon – AI for Cybersecurity & Digital Trust**.

---

## 🚀 Features

* 🔍 **AI-Powered Threat Detection** using Google Gemini
* 📧 Analyze Emails, SMS, and URLs
* ⚠️ Detects:

  * Phishing attempts
  * Social engineering attacks
  * Fake urgency tactics
  * Impersonation scams
* 🎯 **Risk Score (0–100%)**
* 🚨 **Color-coded Alerts**

  * 🟥 High Risk
  * 🟨 Suspicious
  * 🟩 Safe
* 📋 Displays clear **red flags & reasoning**
* 🌐 Clean and modern Streamlit UI

---


<div style="display: flex; justify-content: centre;">
   <img src="img.jpg" alt="Description of image 2" style="width: 1068px; height: 453px; margin-right: 30px;">



## 🧠 How It Works

1. User inputs suspicious text (email/SMS/URL)
2. Backend sends data to **Google Gemini API**
3. AI analyzes:

   * Language patterns
   * Urgency signals
   * Malicious intent
4. Returns structured JSON:

   ```json
   {
     "status": "High Risk",
     "risk_score": 87,
     "red_flags": [
       "Urgent language used",
       "Suspicious URL detected"
     ]
   }
   ```
5. UI displays results visually

---

## 🛠️ Tech Stack

* **Frontend:** Streamlit
* **Backend:** Python
* **AI Engine:** Google Gemini API (`google-generativeai`)
* **Environment Management:** python-dotenv

---

## 📁 Project Setup

### 1️⃣ Create Project Folder & Setup Environment

```bash
mkdir phish_app
cd phish_app

python -m venv venv
venv\Scripts\activate   # Windows
# OR
source venv/bin/activate   # Mac/Linux
```

---

### 2️⃣ Install Dependencies

```bash
pip install streamlit google-generativeai python-dotenv
```

---

### 3️⃣ Create `.env` File

```env
GEMINI_API_KEY=your_api_key_here
```

---

### 4️⃣ Run the Application

```bash
streamlit run app.py
```

---

## 🔐 Deployment (Streamlit Cloud)

Add your API key in **Secrets**:

```
GEMINI_API_KEY = "your_api_key_here"
```

---

## ⚠️ Error Handling

* Shows warning if input is empty
* Handles API failures gracefully
* Prevents crashes from invalid JSON responses

---

## 🎯 Use Case

PhishGuard helps:

* Individuals detect scam messages
* Organizations improve email security awareness
* Developers explore AI in cybersecurity

---

## 🏆 Hackathon Project

Developed for:
**Google Developer Groups Hackathon**
Track: *AI for Cybersecurity & Digital Trust*

---

## 🔮 Future Improvements

* 📊 Analytics dashboard
* 🌐 Browser extension
* 📱 Mobile app integration
* 🧠 Advanced ML hybrid models

---

## 👨‍💻 Author

R SIVASUBRAHMANIAN

---

