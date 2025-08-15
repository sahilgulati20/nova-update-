from flask import Flask, jsonify, render_template
import subprocess
import os
import sys

app = Flask(__name__)

@app.route('/')
def home():
    return render_template("index.html")  # Show start button

@app.route('/start', methods=['POST'])
def start_nova():
    try:
        main_script = os.path.join(os.path.dirname(__file__), "main.py")

        if not os.path.exists(main_script):
            return jsonify({"status": "error", "message": "main.py not found"}), 404

        # Use sys.executable to make sure it uses the same Python environment
        subprocess.Popen([sys.executable, main_script])
        return jsonify({"status": "started", "message": "Nova has started speaking."})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
