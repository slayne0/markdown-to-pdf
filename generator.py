import os
import sys
import glob
import re
import base64
import mimetypes
import markdown
from xhtml2pdf import pisa

def integrer_images_base64(html, dossier_base):
    def remplacer_src(match):
        src = match.group(1)
        if src.startswith(('http://', 'https://', 'data:')):
            return match.group(0)
        
        chemin_relatif = src.replace('%20', ' ').lstrip('/\\')
        chemin_complet = os.path.normpath(os.path.join(dossier_base, chemin_relatif))
        
        if os.path.exists(chemin_complet):
            mime_type, _ = mimetypes.guess_type(chemin_complet)
            if not mime_type:
                mime_type = 'image/png'
            with open(chemin_complet, 'rb') as img_file:
                encoded = base64.b64encode(img_file.read()).decode('utf-8')
            return f'<img src="data:{mime_type};base64,{encoded}"'
        else:
            print(f"⚠️ Attention : Image introuvable -> {chemin_complet}")
            return match.group(0)

    return re.sub(r'<img[^>]+src="([^"]+)"', remplacer_src, html)


def generer_pdf(fichier_md, fichier_pdf_sortie):
    dossier_base = os.path.dirname(os.path.abspath(fichier_md))

    # 1. Lire le contenu du fichier Markdown
    with open(fichier_md, 'r', encoding='utf-8') as f:
        texte_md = f.read()

    # Convertir la syntaxe Obsidian ![[image.png]] en Markdown standard ![](image.png)
    texte_md = re.sub(r'!\[\[(.*?)\]\]', r'![](\1)', texte_md)

    # 2. Convertir le Markdown en HTML
    corps_html = markdown.markdown(
        texte_md, 
        extensions=['extra', 'tables', 'fenced_code']
    )

    # 3. Intégrer les images directement dans le HTML
    corps_html = integrer_images_base64(corps_html, dossier_base)

    # 4. Ajouter le style CSS inspiré de la charte OTERIA
    html_complet = f"""
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <style>
            @page {{
                size: A4;
                margin: 2cm 1.8cm 2.2cm 1.8cm;
                @frame header_frame {{
                    -pdf-frame-content: header_content;
                    left: 1.8cm; width: 17.4cm; top: 0.8cm; height: 1cm;
                }}
                @frame footer_frame {{
                    -pdf-frame-content: footer_content;
                    left: 1.8cm; width: 17.4cm; bottom: 0.8cm; height: 1cm;
                }}
            }}

            body {{
                font-family: Helvetica, Arial, sans-serif;
                line-height: 1.45;
                color: #222222;
                font-size: 10pt;
            }}

            /* En-tête et pied de page */
            #header_content {{
                font-size: 8pt;
                font-weight: bold;
                color: #ff2e63;
                text-transform: uppercase;
                letter-spacing: 1px;
            }}
            #footer_content {{
                font-size: 8pt;
                color: #777777;
                border-top: 1px solid #eeeeee;
                padding-top: 4px;
            }}

            /* Titre principal (H1) */
            h1 {{
                font-size: 20pt;
                font-weight: bold;
                color: #111111;
                border-bottom: 3px solid #ff2e63;
                padding-bottom: 6px;
                margin-top: 10px;
                margin-bottom: 18px;
            }}

            /* Titres de section (H2) style cartouche rose */
            h2 {{
                font-size: 12pt;
                font-weight: bold;
                color: #ffffff;
                background-color: #ff2e63;
                padding: 6px 12px;
                margin-top: 22px;
                margin-bottom: 12px;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }}

            /* Sous-titres (H3) */
            h3 {{
                font-size: 11pt;
                font-weight: bold;
                color: #111111;
                margin-top: 16px;
                margin-bottom: 6px;
            }}

            /* Sous-sections (H4) en rose */
            h4 {{
                font-size: 10pt;
                font-weight: bold;
                color: #ff2e63;
                margin-top: 12px;
                margin-bottom: 4px;
            }}

            /* Paragraphes et listes */
            p {{
                margin-top: 0;
                margin-bottom: 10px;
            }}
            ul, ol {{
                margin-top: 4px;
                margin-bottom: 12px;
                padding-left: 20px;
            }}
            li {{
                margin-bottom: 4px;
            }}

            /* Encadrés (Blockquotes > en Markdown) */
            blockquote {{
                background-color: #fff0f4;
                border-left: 4px solid #ff2e63;
                margin: 14px 0;
                padding: 10px 14px;
                color: #222222;
            }}
            blockquote p:last-child {{
                margin-bottom: 0;
            }}

            /* Code inline (entre ` `) */
            code {{
                background-color: #f4f4f6;
                color: #d61c4e;
                font-family: Courier, monospace;
                font-size: 9.5pt;
                padding: 1px 4px;
            }}

            /* Blocs de code (entre ``` ``` ou indentés) */
            pre {{
                background-color: #1a1a1a;
                color: #f8f8f2;
                padding: 10px 12px;
                font-family: Courier, monospace;
                font-size: 9pt;
                line-height: 1.35;
                margin: 12px 0;
                border-left: 4px solid #ff2e63;
            }}
            pre code {{
                background-color: #1a1a1a !important;
                color: #f8f8f2 !important;
                padding: 0;
            }}

            /* Tableaux style OTERIA */
            table {{
                width: 100%;
                border-collapse: collapse;
                margin: 16px 0;
                font-size: 9.5pt;
            }}
            th {{
                color: #ff2e63;
                font-weight: bold;
                text-transform: uppercase;
                font-size: 8.5pt;
                text-align: left;
                padding: 8px 6px;
                border-bottom: 2px solid #ff2e63;
                background-color: #ffffff;
            }}
            td {{
                padding: 7px 6px;
                text-align: left;
                border-bottom: 1px solid #e6e6e6;
                vertical-align: top;
            }}
            tr:nth-child(even) td {{
                background-color: #fafafa;
            }}

            /* Images et captures d'écran */
            img {{
                max-width: 100%;
                height: auto;
                display: block;
                margin: 15px auto;
                border: 1px solid #dddddd;
            }}
        </style>
    </head>
    <body>
        <div id="header_content">
            OTERIA &bull; BACHELOR 1 &bull; RAPPORT TECHNIQUE
        </div>

        {corps_html}

        <div id="footer_content">
            Dossier technique Markdown &rarr; PDF &nbsp;|&nbsp; Page <pdf:pagenumber> / <pdf:pagecount>
        </div>
    </body>
    </html>
    """

    # 5. Générer le fichier PDF
    with open(fichier_pdf_sortie, "wb") as fichier_pdf:
        statut = pisa.CreatePDF(html_complet, dest=fichier_pdf)

    if not statut.err:
        print(f"✅ Succès : Le fichier '{fichier_pdf_sortie}' a été généré avec la charte graphique.")
    else:
        print("❌ Une erreur est survenue lors de la création du PDF.")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        fichier_entree = sys.argv[1]
    else:
        fichiers_md = glob.glob("*.md")
        if not fichiers_md:
            print("Erreur : Aucun fichier .md trouvé dans ce dossier.")
            sys.exit(1)
        fichier_entree = fichiers_md[0]

    fichier_sortie = os.path.splitext(fichier_entree)[0] + ".pdf"
    
    print(f"Conversion de '{fichier_entree}' en cours...")
    generer_pdf(fichier_entree, fichier_sortie)
