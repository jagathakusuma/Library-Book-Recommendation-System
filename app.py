from flask import Flask, request, render_template_string, redirect, url_for, session
import csv
import os
import datetime

app = Flask(__name__)
app.secret_key = 'joshna_secret_key'

# Create history.csv if not exists
if not os.path.exists("history.csv"):
    with open("history.csv", "w", newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Name", "Email", "Genre", "Time"])

# ----------------- LOGIN PAGE ------------------
LOGIN_TEMPLATE = '''

<!DOCTYPE html><html>
<head>
  <title>Login - Library</title>
  <style>
    body {
    background: url('/static/images/bookshelf.jpg') no-repeat center center fixed;
      background-size: cover;
      font-family: 'Segoe UI', sans-serif;
      display: flex;
      justify-content: center;
      align-items: center;
      height: 100vh;
      margin: 0;
    }
    .login-box {
      background: rgba(255, 255, 255, 0.9);
      padding: 40px;
      border-radius: 12px;
      text-align: center;
      box-shadow: 0 4px 10px rgba(0, 0, 0, 0.3);
    }
    h2 {
      margin-bottom: 20px;
      color: #3e3e3e;
    }
    input {
      padding: 12px;
      width: 100%;
      margin-bottom: 20px;
      border-radius: 8px;
      border: 2px solid #009688;
      font-size: 16px;
      color: #333;
    }
    button {
      padding: 12px 24px;
      font-size: 16px;
      background-color: #009688;
      color: white;
      border: none;
      border-radius: 8px;
      cursor: pointer;
      transition: background-color 0.3s ease;
    }
    button:hover {
      background-color: #00796b;
    }
  </style>
</head>
<body>
  <div class="login-box">
    <h2>😎 Let's get you inside the library!</h2>
    <form method="post">
      <input name="name" placeholder="Your Name" required><br>
      <input name="email" placeholder="Your Email" required><br>
      <button type="submit">Login</button>
    </form>
  </div>
</body>
</html>
'''

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        session['name'] = request.form['name']
        session['email'] = request.form['email']
        return redirect(url_for('index'))
    return render_template_string(LOGIN_TEMPLATE)

# ----------------- MAIN RECOMMENDER PAGE ------------------
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Library Book Recommender</title>
  <link rel="icon" href="https://cdn-icons-png.flaticon.com/512/2232/2232688.png" type="image/png">
  <style>
    body {
      font-family: 'Segoe UI', sans-serif;
      margin: 0;
      padding: 0;
      background: url('https://images.unsplash.com/photo-1512820790803-83ca734da794') no-repeat center center fixed;
      background-size: cover;
      transition: background-color 0.5s ease, color 0.5s ease;
      color: #fff;
    }
    body.light {
      background-color: #f2f2f2;
      color: #222;
    }
    .overlay {
      background: rgba(255, 255, 255, 0.85);
      min-height: 100vh;
      padding: 20px;
    }
    body.dark .overlay {
      background: rgba(0, 0, 0, 0.85);
      color: white;
    }
    h1, h2, h3, p, label {
      text-align: center;
    }
    h1, .about, .thank-you-message {
      color: inherit;
    }
    .about {
      background-color: rgba(0,0,0,0.5);
      padding: 10px;
      border-radius: 10px;
      margin-bottom: 20px;
    }
    .card {
      background-color: rgba(255, 255, 255, 0.9);
      border-radius: 12px;
      padding: 15px;
      margin: 15px auto;
      max-width: 600px;
      box-shadow: 0 4px 12px rgba(0,0,0,0.2);
      display: flex;
      gap: 15px;
      align-items: center;
      animation: slideUp 0.6s ease;
    }
    .card img {
      width: 100px;
      height: 150px;
      object-fit: cover;
      border-radius: 8px;
    }
    body.dark .card {
      background-color: rgba(40,40,40,0.9);
      color: white;
    }
    .book-info h3 {
      margin: 0 0 5px 0;
    }
    .book-info p {
      margin: 2px 0;
    }
    form {
      text-align: center;
      margin-bottom: 20px;
    }
    select, button {
      padding: 10px;
      font-size: 16px;
      margin: 0 5px;
      border-radius: 5px;
    }
    .theme-toggle {
      position: fixed;
      top: 10px;
      right: 10px;
      padding: 8px 12px;
      cursor: pointer;
      font-weight: bold;
    }
    .thank-you-message {
      text-align: center;
      font-size: 24px;
      color: #009688;
      margin-top: 30px;
      animation: fadeIn 1s ease;
    }
    .no-result {
      text-align: center;
      font-size: 20px;
      color: red;
      margin-top: 30px;
    }
    a.book-link {
      display: inline-block;
      margin-top: 8px;
      padding: 6px 12px;
      background-color: #009688;
      color: white;
      text-decoration: none;
      border-radius: 6px;
      font-weight: bold;
    }
    body.dark a.book-link {
      background-color: #00e1c2;
      color: #000;
    }

    @keyframes fadeIn {
      from { opacity: 0; transform: scale(0.9); }
      to { opacity: 1; transform: scale(1); }
    }
    @keyframes slideUp {
      from { opacity: 0; transform: translateY(30px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .top-left {
      position: fixed;
      top: 10px;
      left: 10px;
    }

    .top-left a {
      padding: 8px 12px;
      background: #607d8b;
      color: white;
      text-decoration: none;
      border-radius: 6px;
    }
  </style>
</head>
<body class="light">
  <div class="theme-toggle" onclick="toggleTheme()">🌙 Dark Mode</div>
  <div class="top-left">
    <a href="/history">📜 View History</a>
  </div>
  <div class="overlay">
    <h1>📚 Library Book Recommender</h1>
    <div class="about">
      <p>Welcome {{ name }} 👋! Choose a genre and discover books you'll love 💫</p>
    </div>
    <form method="post">
      <label for="genre">Choose a Genre:</label>
      <select name="genre" id="genre" required>
        <option value="">-- Select Genre --</option>
        {% for g in genres %}
          <option value="{{ g }}" {% if selected_genre == g %}selected{% endif %}>{{ g }}</option>
        {% endfor %}
      </select>
      <button type="submit">Recommend</button>
    </form>

    {% if books %}
      <h2 class="thank-you-message">Thanks for choosing! 🎉 {{ ['📚','✨','🎈','💖','🤩','🚀','👍']|random }}</h2>
      {% for book in books %}
        <div class="card">
          <img src="{{ book[3] }}" alt="Book Cover">
          <div class="book-info">
            <h3>{{ book[0] }}</h3>
            <p><strong>Author:</strong> {{ book[1] }}</p>
            <p><strong>Genre:</strong> {{ book[2] }}</p>
            <a class="book-link" href="{{ book[4] }}" target="_blank">📖 CLICK HERE</a>
          </div>
        </div>
      {% endfor %}
    {% elif searched %}
      <div class="no-result">No books found for the selected genre.</div>
    {% endif %}
  </div>

  <script src="https://cdn.jsdelivr.net/npm/canvas-confetti@1.5.1/dist/confetti.browser.min.js"></script>
  <script>
    document.addEventListener("DOMContentLoaded", function () {
      const savedTheme = localStorage.getItem("theme") || "light";
      document.body.className = savedTheme;
      document.querySelector('.theme-toggle').innerText = savedTheme === 'dark' ? '☀ Light Mode' : '🌙 Dark Mode';
    });

    function toggleTheme() {
      const body = document.body;
      const isLight = body.classList.contains("light");
      body.className = isLight ? "dark" : "light";
      localStorage.setItem("theme", isLight ? "dark" : "light");
      document.querySelector('.theme-toggle').innerText = isLight ? '☀ Light Mode' : '🌙 Dark Mode';
    }

    {% if books %}
    setTimeout(() => {
      for (let i = 0; i < 4; i++) {
        confetti({
          particleCount: 100,
          spread: 60,
          origin: { y: 0.6 }
        });
      }
    }, 500);
    {% endif %}
  </script>
</body>
</html>
'''

@app.route('/', methods=['GET', 'POST'])
def index():
    if 'name' not in session or 'email' not in session:
        return redirect(url_for('login'))

    books = []
    searched = False
    genres_set = set()
    selected_genre = None

    with open('books_final_real_links.csv', newline='', encoding='ISO-8859-1') as csvfile:
        reader = csv.reader(csvfile)
        header = next(reader)
        all_rows = [row for row in reader if len(row) >= 5]
        for row in all_rows:
            genres_set.add(row[2])

        genres = sorted(genres_set)

        if request.method == 'POST':
            searched = True
            selected_genre = request.form['genre'].strip().lower()
            books = [row for row in all_rows if selected_genre == row[2].strip().lower()]

            # Save to history.csv
            with open('history.csv', 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([session['name'], session['email'], request.form['genre'], datetime.datetime.now()])

            return render_template_string(HTML_TEMPLATE, books=books, genres=genres,
                                          selected_genre=request.form['genre'], searched=searched, name=session['name'])

    return render_template_string(HTML_TEMPLATE, books=[], genres=genres,
                                  selected_genre=None, searched=searched, name=session['name'])

@app.route('/history')
def history():
    if 'name' not in session:
        return redirect(url_for('login'))
    with open("history.csv", newline='') as f:
        reader = csv.reader(f)
        data = list(reader)[1:]
    return render_template_string('''
    <h2>📜 History of Visitors</h2>
    <table border="1" style="margin:auto; padding:10px;">
      <tr><th>Name</th><th>Email</th><th>Genre</th><th>Time</th></tr>
      {% for row in history %}
        <tr><td>{{ row[0] }}</td><td>{{ row[1] }}</td><td>{{ row[2] }}</td><td>{{ row[3] }}</td></tr>
      {% endfor %}
    </table>
    <div style="text-align:center; margin-top:20px;"><a href="/">⬅ Back to Library</a></div>
    ''', history=data)

if __name__ == '__main__':
    app.run(debug=True)
    