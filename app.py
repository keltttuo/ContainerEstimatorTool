from flask import Flask, render_template, request, jsonify
from py3dbp import Packer, Bin, Item
import plotly.graph_objects as go

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/estimate', methods=['POST'])
def estimate_container():
    packages = request.get_json()

    # Define container specs as tuples: (name, length, width, height, max_weight)
    container_specs = [
    ("20ft", 589, 235, 239, 28000),
    ("40ft", 1203, 235, 239, 30000)
    ]

# Sort containers by internal volume (smallest first)
    container_specs.sort(key=lambda c: c[1] * c[2] * c[3])

# Create Bin objects in sorted order
    containers = {name: Bin(name, l, w, h, max_w) for name, l, w, h, max_w in container_specs}

    for container_name, container in containers.items():
        packer = Packer()
        packer.add_bin(container)

        
        for i, pkg in enumerate(packages):
            length = pkg.get('length', 0)
            width = pkg.get('width', 0)
            height = pkg.get('height', 0)
            quantity = pkg.get('quantity', 1)
            weight = pkg.get('weight', 1)
            stackable = pkg.get('stackable', True)

            # If not stackable, force height to container height
            adjusted_height = 238 if not stackable else height

            for q in range(quantity):
                packer.add_item(Item(f"pkg_{i}_{q}", length, width, adjusted_height, weight))
            
        packer.pack()

        total_items = sum(pkg['quantity'] for pkg in packages)

        print(f"Trying {container_name}: {len(container.items)} packed out of {total_items}")

        if len(container.items) == total_items:
            used_volume = sum(item.width * item.height * item.depth for item in container.items)
            total_volume = container.width * container.height * container.depth
            utilization = used_volume / total_volume
            max_weight = int(container.max_weight)
            used_weight = sum(item.weight for item in container.items)

            
            plot_json = generate_3d_plot(container)

            return jsonify({
                "container": container_name,
                "used_volume_percent": round(utilization * 100, 2),
                "used_weight_percent": round(used_weight / max_weight * 100, 2),
                "items_packed": len(container.items),
                "plot_json": plot_json
            })

    return jsonify({"container": "Multiple containers needed or items don't fit in standard sizes."})


def generate_3d_plot(container):
    fig = go.Figure()

    for item in container.items:
        x, y, z = item.position
        fig.add_trace(go.Mesh3d(
            x=[x, x+item.width, x+item.width, x, x, x+item.width, x+item.width, x],
            y=[y, y, y+item.depth, y+item.depth, y, y, y+item.depth, y+item.depth],
            z=[z, z, z, z, z+item.height, z+item.height, z+item.height, z+item.height],
            color='lightblue',
            opacity=0.60,
            flatshading=True,
            name=item.name
        ))

    fig.update_layout(
        scene=dict(
            xaxis_title='Width',
            yaxis_title='Depth',
            zaxis_title='Height',
            aspectmode='manual',
            aspectratio=dict(x=1, y=1, z=2)
        ),
        title=f"Load Plan for {container.name} Container"
    )

    return fig.to_json()


if __name__ == '__main__':
    app.run(debug=True)