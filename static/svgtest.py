def draw_diagonal(x, y, x2, y2, color):
    return f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="{color}"/>' 

svg = f'''
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" style="border: 1px solid #ccc">
  {draw_diagonal(0, 0, 100, 100, "black")}
</svg>
'''

with open("test.html", "w") as f:
    f.write(svg)