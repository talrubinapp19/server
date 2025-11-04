import os
from flask import Flask, request, redirect, url_for, send_from_directory, render_template_string

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

HTML_PAGE = """
<html>
<head><title>Simple File Server</title></head>
<body>
<h2>Simple File Server</h2>
<form method="post" enctype="multipart/form-data">
  <input type="file" name="file">
  <input type="submit" value="Upload">
</form>
<h3>Available files:</h3>
<ul>
{% for filename in files %}
  <li><a href="{{ url_for('download_file', filename=filename) }}">{{ filename }}</a></li>
{% endfor %}
</ul>
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        if 'file' not in request.files:
            return "No file part", 400
        file = request.files['file']
        if file.filename == '':
            return "No selected file", 400
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)
        return redirect('/')
    files = os.listdir(app.config['UPLOAD_FOLDER'])
    return render_template_string(HTML_PAGE, files=files)

@app.route('/uploads/<filename>')
def download_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host='0.0.0.0', port=port)
