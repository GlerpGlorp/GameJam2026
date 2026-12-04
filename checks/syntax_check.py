import ast
for path in ('main.py', 'scenes/side_view.py', 'scenes/top_down.py'):
    with open(path, encoding='utf-8') as source:
        ast.parse(source.read(), filename=path)
print('Syntax OK')
