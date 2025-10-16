from py3dbp import Packer, Bin, Item
import plotly.graph_objects as go

# Create a container (Bin)
container = Bin("40ft", 1203, 235, 239, 30000)

# Create a packer and add the container
packer = Packer()
packer.add_bin(container)

# Add some sample items
items = [
    Item("Box1", 100, 100, 100, 10),
    Item("Box2", 120, 110, 90, 12),
    Item("Box3", 80, 100, 100, 8),
    Item("Box4", 60, 60, 60, 5),
    Item("Box5", 200, 100, 100, 15)
]

for item in items:
    packer.add_item(item)

# Perform packing
packer.pack()

# Extract packed items from the container
packed_items = container.items

# Create 3D shapes for each item
fig = go.Figure()

# Add each packed item as a 3D box
for item in packed_items:
    x0, y0, z0 = item.position
    x1 = x0 + item.width
    y1 = y0 + item.height
    z1 = z0 + item.depth

    fig.add_trace(go.Mesh3d(
        x=[x0, x1, x1, x0, x0, x1, x1, x0],
        y=[y0, y0, y1, y1, y0, y0, y1, y1],
        z=[z0, z0, z0, z0, z1, z1, z1, z1],
        color='lightblue',
        opacity=0.5,
        name=item.name
    ))

# Set layout
fig.update_layout(
    scene=dict(
        xaxis_title='Width (cm)',
        yaxis_title='Height (cm)',
        zaxis_title='Depth (cm)'
    ),
    title="3D Packing Visualization"
)

# Show the plot
fig.show()