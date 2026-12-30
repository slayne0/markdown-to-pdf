import os
import markdown
from weasyprint import HTML

def generer_pdf(fichier_md, fichier_pdf_sortie):
    # 1. Lire le contenu du fichier Markdown
    with open(fichier_md, 'r', encoding='utf-8') as f:
        texte_md = f.read()

    # 2. Convertir le Markdown en HTML (avec support des tableaux et blocs de code)
    corps_html = markdown.markdown(
        texte_md, 
        extensions=['extra', 'codehilite', 'tables']
    )

    # 3. Ajouter du CSS pour un rendu professionnel et gérer la taille des images
    html_complet = f"""
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <style>
            @page {{
                size: A4;
                margin: 2cm;
            }}
            body {{
                font-family: 'Helvetica', 'Arial', sans-serif;
                line-height: 1.6;
                color: #333;
                font-size: 11pt;
            }}
            h1, h2, h3 {{
                color: #1a252f;
                border-bottom: 1px solid #eee;
                padding-bottom: 5px;
            }}
            img {{
                max-width: 100%;
                height: auto;
                display: block;
                margin: 20px auto;
                border-radius: 4px;
            }}
            code {{
                background-color: #f4f4f4;
                padding: 2px 5px;
                border-radius: 3px;
                font-family: monospace;
            }}
            pre {{
                background-color: #f4f4f4;
                padding: 15px;
                border-radius: 5px;
                overflow-x: auto;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin: 20px 0;
            }}
            th, td {{
                border: 1px solid #ddd;
                padding: 8px;
                text-align: left;
            }}
            th {{
                background-color: #f8f9fa;
            }}
        </style>
    </head>
    <body>
        {corps_html}
    </body>
    </html>
    """

    # 4. Définir le dossier de base pour que WeasyPrint trouve les images locales
    dossier_base = os.path.dirname(os.path.abspath(fichier_md))

    # 5. Générer le PDF
    HTML(string=html_complet, base_url=dossier_base).write_pdf(fichier_pdf_sortie)
    print(f"Succès : Le fichier '{fichier_pdf_sortie}' a été généré.")

# Exemple d'utilisation
if __name__ == "__main__":
    generer_pdf("document.md", "resultat.pdf")
