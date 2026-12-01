## 📦 2. Clone the Repository

```sh
git clone https://github.com/<username>/<repo-name>.git
cd <repo-name>
```

---

## 🧪 3. Create a Virtual Environment

### **Create venv**

```sh
python -m venv venv
```

### **Activate venv (Windows)**

```sh
venv\Scripts\activate
```

You should now see:

```
(venv) C:\your\path>
```

---

## 📥 4. Install Dependencies

If you don't have a requirements file yet:

```sh
pip install streamlit pandas numpy plotly bcrypt streamlit_autorefresh
```

---

## ▶️ 5. Run the Streamlit Dashboard

While the virtual environment is active:

```sh
streamlit run dashboard_test.py
```

Streamlit will automatically open a browser window:

```
Local URL: http://localhost:8501
```
