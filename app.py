from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/estimate', methods=['POST'])
def estimate_container():
    packages = request.get_json()
    total_volume = 0

    for pkg in packages:
        length = pkg.get('length', 0)
        width = pkg.get('width', 0)
        height = pkg.get('height', 0)
        quantity = pkg.get('quantity', 0)
        volume = length * width * height * quantity
        total_volume += volume

    if total_volume <= 590 * 235 * 239:
        recommended = "20ft"
    elif total_volume <= 1203 * 235 * 239:
        recommended = "40ft"
    else:
        recommended = "Multiple containers needed"

    return jsonify({"container": recommended})

if __name__ == '__main__':
    app.run(debug=True)