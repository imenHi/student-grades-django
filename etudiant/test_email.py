import smtplib
from email.message import EmailMessage

msg = EmailMessage()
msg.set_content("Test de l'envoi de mail depuis script Python.")
msg['Subject'] = 'Test SMTP'
msg['From'] = 'imenhichri360@gmail.com'
msg['To'] = 'imenhichri360@gmail.com'

try:
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    server.login('imenhichri360@gmail.com', 'gyxggbttitgfgiaj')
    server.send_message(msg)
    server.quit()
    print("✅ Email envoyé avec succès.")
except Exception as e:
    print("❌ Erreur :", e)
