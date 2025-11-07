import os
p = r'C:\Users\prave\Documents\Gemini-Pro[1]\Gemini-Pro'
print('checking path:', p)
print('exists:', os.path.exists(p))
try:
    print('parent listing:', os.listdir(r'C:\Users\prave\Documents'))
except Exception as e:
    print('list error:', e)

print('cwd:', os.getcwd())
