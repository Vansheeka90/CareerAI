# CareerAI – AI-Powered Career & Placement Assistant

CareerAI is an intelligent career guidance and placement prediction platform designed to help students understand their placement opportunities and prepare for their professional careers.

## 🚀 Features

- **Placement Prediction:** Predicts placement chances based on academic performance and skills.
- **AI Career Assistant:** Provides career guidance, interview preparation and resume assistance.
- **Multiple Streams:** Supports Engineering, MBA, BBA, BCA, B.Com, B.Sc, BA and MCA.
- **User Authentication:** Secure signup and login functionality.
- **Prediction History:** Automatically saves users' prediction records.
- **User Profile:** Allows users to manage their profile and change passwords.
- **Admin Dashboard:** Provides an overview of registered users and predictions.

## 🛠️ Technologies Used

- Python
- Flask
- Streamlit (planned deployment version)
- HTML
- CSS
- JavaScript
- SQLite
- Scikit-learn
- Pandas
- NumPy
- Google Gemini API

## 📂 Project Structure

```text
CareerAI/
│
├── database/
│   └── careerai.db
│
├── ml/
│   ├── predict.py
│   └── placement_model.pkl
│
├── static/
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── signup.html
│   └── admin.html
│
├── server.py
├── database.py
├── requirements.txt
├── .env
└── README.md
```

## ⚙️ Installation

1. Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_LINK
```

2. Open the project folder:

```bash
cd CareerAI
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Configure your `.env` file:

```env
SECRET_KEY=your_secret_key
GEMINI_API_KEY=your_gemini_api_key
ADMIN_EMAIL=your_admin_email
```

5. Run the application:

```bash
python server.py
```

6. Open in your browser:

```text
http://127.0.0.1:5000
```

## 🔐 Security

- Passwords are securely handled using password hashing.
- User prediction history is associated with individual accounts.
- API keys and secret credentials should be stored in environment variables.
- Never upload `.env` or private credentials to GitHub.

## 🌟 Future Enhancements

- Streamlit-based web interface.
- Cloud database integration.
- Improved machine learning prediction models.
- More career and internship recommendations.
- Live deployment through Streamlit Community Cloud.

## 👩‍💻 Project Status

Currently under development.

---

**CareerAI – Predict Your Potential, Prepare Your Future.**