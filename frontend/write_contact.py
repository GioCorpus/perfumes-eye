content = base64.b64decode(open('contact_b64.txt').read().strip())  
with open('src/routes/ContactPage.tsx', 'w', encoding='utf-8') as f:  
    f.write(content)  
print('ContactPage.tsx written') 
