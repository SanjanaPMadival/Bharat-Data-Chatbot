````markdown
# 🇮🇳 Bharat Data Chatbot

An **AI-powered web application** that connects users with real-time **government data insights** — including agriculture, crop yield, and climate information — using open APIs from **data.gov.in**.  
Built with a **Python backend**, **React + Vite frontend**, and **MongoDB database** for secure and scalable performance.

---

## 🚀 Getting Started

### 🖥️ Frontend Setup

#### Step 1: Clone the repository
```bash
git clone https://github.com/SanjanaPMadival/Bharat-Data-Chatbot.git
````

#### Step 2: Navigate to the project folder

```bash
cd Bharat-Data-Chatbot
```

#### Step 3: Install dependencies

```bash
npm i
```

#### Step 4: Start the development server

```bash
npm run dev
```

The frontend will start on a local development server with **auto-reload** and **instant preview**.

---

### ⚙️ Backend Setup (Python + MongoDB)

#### Step 1: Navigate to the backend folder

```bash
cd backend
```

#### Step 2: Create and activate a virtual environment

```bash
python -m venv venv
venv\Scripts\activate      # For Windows
# OR
source venv/bin/activate   # For macOS/Linux
```

#### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

#### Step 4: Start the backend server

If using **FastAPI**, run:

```bash
uvicorn main:app --reload
```

If using **Flask**, run:

```bash
python app.py
```

---

### 🗄️ Database Setup (MongoDB)

1. Create a **MongoDB Atlas** account or run MongoDB locally.
2. Copy your **MongoDB connection URI**, e.g.:

   ```
   mongodb+srv://<username>:<password>@cluster.mongodb.net/
   ```
3. Add it to your `.env` file in the backend folder:

   ```
   MONGO_URI=<your_mongodb_connection_string>
   ```

---

## 🧰 Tech Stack

### 🌐 Frontend

* ⚛️ **React**
* ⚡ **Vite**
* 🧩 **shadcn/ui**
* 🎨 **Tailwind CSS**

### 🧠 Backend

* 🐍 **Python**
* 🚀 **FastAPI / Flask**
* 🍃 **MongoDB**

### ☁️ APIs

* 🛰️ **data.gov.in API** — Government open data (Agriculture, Weather, etc.)

---

## 💡 Features

* 🤖 AI chatbot that answers data-driven questions
* 🌾 Integration with agriculture and climate datasets
* 🔐 User authentication and session management
* 📊 Interactive and responsive dashboard
* 🧠 Smart insights powered by ML (optional extension)

---

## 🧩 Example `.env` File

```
MONGO_URI=mongodb+srv://<username>:<password>@cluster.mongodb.net/
API_KEY=<your_data_gov_in_api_key>
SECRET_KEY=<your_jwt_secret_key>
```

---

## 🧭 Project Structure

```
Bharat-Data-Chatbot/
├── backend/
│   ├── main.py / app.py
│   ├── models/
│   ├── routes/
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   ├── public/
│   ├── vite.config.ts
│   └── package.json
└── README.md
```

---

## 👩‍💻 Author

**Sanjana P Madival**
GitHub: [@SanjanaPMadival](https://github.com/SanjanaPMadival)

---

## 🪪 License

This project is open-source under the **MIT License**.

---

✨ **Explore India’s data through AI-powered insights!**





